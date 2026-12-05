package main

import (
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json/jsontext"
	"errors"
	"net/http"
	"slices"

	"github.com/jackc/pgx/v5"

	"klingon/db"
)

// commitOnce runs one mutation and its idempotency record in a single transaction.
func (s *server) commitOnce(
	r *http.Request, body []byte, status int, mutate func(pgx.Tx) (any, error),
) (response, error) {
	ctx := r.Context()
	transaction, err := s.pool.Begin(ctx)
	if err != nil {
		return response{}, err
	}
	// A rollback after a successful commit does nothing.
	defer transaction.Rollback(ctx)
	queries := db.New(transaction)
	key := headerText(r, "Idempotency-Key")
	if key != "" {
		if err := queries.LockIdempotencyKey(ctx, faction+":"+key); err != nil {
			return response{}, err
		}
	}
	replay, found, err := findReplay(ctx, queries, r, body)
	if found || err != nil {
		return replay, err
	}
	value, err := mutate(transaction)
	if err != nil {
		return response{}, err
	}
	result, err := jsonResponse(status, value)
	if err != nil {
		return response{}, err
	}
	if key != "" {
		if err := saveOutcome(ctx, queries, r, body, result); err != nil {
			return response{}, err
		}
	}
	return result, transaction.Commit(ctx)
}

func findReplay(ctx context.Context, queries *db.Queries, r *http.Request, body []byte) (response, bool, error) {
	key := headerText(r, "Idempotency-Key")
	if key == "" {
		return response{}, false, nil
	}
	saved, err := queries.FindSavedOutcome(ctx, db.FindSavedOutcomeParams{Faction: faction, IdempotencyKey: key})
	if errors.Is(err, pgx.ErrNoRows) {
		return response{}, false, nil
	}
	if err != nil {
		return response{}, false, err
	}
	hash, err := hashRequest(r, body)
	if err != nil {
		return response{}, false, err
	}
	if saved.RequestHash != hash {
		return response{}, false, newProblem(
			http.StatusUnprocessableEntity, "Idempotency-Key %q was already used for a different request", key)
	}
	return response{int(saved.StatusCode), saved.ResponseBody}, true, nil
}

func saveOutcome(ctx context.Context, queries *db.Queries, r *http.Request, body []byte, result response) error {
	hash, err := hashRequest(r, body)
	if err != nil {
		return err
	}
	return queries.SaveOutcome(ctx, db.SaveOutcomeParams{
		Faction:        faction,
		IdempotencyKey: headerText(r, "Idempotency-Key"),
		RequestHash:    hash,
		StatusCode:     int32(result.status),
		ResponseBody:   result.body,
	})
}

func hashRequest(r *http.Request, body []byte) (string, error) {
	canonicalBody := jsontext.Value(slices.Clone(body))
	if len(body) > 0 {
		if err := canonicalBody.Canonicalize(); err != nil {
			return "", newProblem(http.StatusUnprocessableEntity, "request body is not valid JSON: %v", err)
		}
	}
	sum := sha256.Sum256([]byte(r.Method + "|" + r.URL.Path + "|" + r.URL.RawQuery + "|" + string(canonicalBody)))
	return hex.EncodeToString(sum[:]), nil
}
