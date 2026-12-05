package main

import (
	"context"
	"encoding/json/jsontext"
	"encoding/json/v2"
	"errors"
	"net/http"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgconn"

	"klingon/db"
)

const (
	faction         = "KLINGON"
	uniqueViolation = "23505"
)

func logNotFound(id string) error {
	return newProblem(http.StatusNotFound, "Klingon log %q does not exist", id)
}

func fetchLog(ctx context.Context, queries *db.Queries, id string) (db.BronzeKlingonLog, error) {
	record, err := queries.GetLog(ctx, id)
	if errors.Is(err, pgx.ErrNoRows) {
		return record, logNotFound(id)
	}
	return record, err
}

func staleVersion(record db.BronzeKlingonLog, expected int32) error {
	return newProblem(http.StatusConflict, "Klingon log %s is at version %d, not %d", record.ID, record.Version, expected)
}

// unmatchedWrite explains why an update or delete failed, which is usually that it matched no row.
func unmatchedWrite(ctx context.Context, queries *db.Queries, id string, expected int32, failure error) error {
	if !errors.Is(failure, pgx.ErrNoRows) {
		return failure
	}
	record, err := fetchLog(ctx, queries, id)
	if err != nil {
		return err
	}
	return staleVersion(record, expected)
}

func createLog(
	ctx context.Context, queries *db.Queries, newLog db.InsertLogParams, traceID string,
) (db.BronzeKlingonLog, error) {
	record, err := queries.InsertLog(ctx, newLog)
	var rejected *pgconn.PgError
	if errors.As(err, &rejected) && rejected.Code == uniqueViolation {
		return record, newProblem(http.StatusConflict, "Klingon log %s already exists", newLog.ID)
	}
	if err != nil {
		return record, err
	}
	return record, appendAudit(ctx, queries, record, "CREATE", traceID, newLog)
}

func changeLog(
	ctx context.Context, queries *db.Queries, id string, expected int32, changes logChanges, action, traceID string,
) (db.BronzeKlingonLog, error) {
	record, err := queries.UpdateLog(ctx, db.UpdateLogParams{
		ThreatRating:    changes.ThreatRating,
		HonorStatus:     changes.HonorStatus,
		BattleEpoch:     changes.BattleEpoch,
		ID:              id,
		ExpectedVersion: expected,
	})
	if err != nil {
		return record, unmatchedWrite(ctx, queries, id, expected, err)
	}
	return record, appendAudit(ctx, queries, record, action, traceID, changes)
}

func deleteLog(
	ctx context.Context, queries *db.Queries, id string, expected int32, traceID string,
) (db.BronzeKlingonLog, error) {
	record, err := queries.DeleteLog(ctx, db.DeleteLogParams{ID: id, ExpectedVersion: expected})
	if err != nil {
		return record, unmatchedWrite(ctx, queries, id, expected, err)
	}
	return record, appendAudit(ctx, queries, record, "DELETE", traceID, record)
}

func appendAudit(
	ctx context.Context, queries *db.Queries, record db.BronzeKlingonLog, action, traceID string, diff any,
) error {
	diffJSON, err := json.Marshal(diff)
	if err != nil {
		return err
	}
	return queries.AppendAudit(ctx, db.AppendAuditParams{
		Faction:       faction,
		EntityID:      record.ID,
		Action:        action,
		RecordVersion: int64(record.Version),
		TraceID:       traceID,
		DiffJsonb:     diffJSON,
	})
}

// explain plans a generated query without running it. The arguments follow the query's parameter order.
func explain(ctx context.Context, transaction pgx.Tx, query string, arguments ...any) (jsontext.Value, error) {
	var plan []byte
	err := transaction.QueryRow(ctx, "EXPLAIN (FORMAT JSON) "+query, arguments...).Scan(&plan)
	return plan, err
}
