package main

import (
	"context"
	"io"
	"net/http"
	"strconv"
	"time"

	"github.com/jackc/pgx/v5"

	"klingon/db"
)

const healthTimeout = 3 * time.Second

func readBody(r *http.Request) ([]byte, error) {
	body, err := io.ReadAll(r.Body)
	if err != nil {
		return nil, invalidRequest(err)
	}
	return body, nil
}

func (s *server) checkHealth(r *http.Request) (response, error) {
	ctx, cancel := context.WithTimeout(r.Context(), healthTimeout)
	defer cancel()
	if _, err := s.pool.Exec(ctx, "SELECT 1"); err != nil {
		return response{}, newProblem(http.StatusServiceUnavailable, "operational data store is unreachable")
	}
	return jsonResponse(http.StatusOK, map[string]string{"status": "healthy"})
}

func (s *server) listLogs(r *http.Request) (response, error) {
	records, err := db.New(s.pool).ListLogs(r.Context())
	if err != nil {
		return response{}, err
	}
	return jsonResponse(http.StatusOK, records)
}

func (s *server) readLog(r *http.Request) (response, error) {
	id, err := parseLogID(r.PathValue("id"))
	if err != nil {
		return response{}, err
	}
	record, err := fetchLog(r.Context(), db.New(s.pool), id)
	if err != nil {
		return response{}, err
	}
	return jsonResponse(http.StatusOK, record)
}

func (s *server) postLog(r *http.Request) (response, error) {
	body, err := readBody(r)
	if err != nil {
		return response{}, err
	}
	newLog, err := parseNewLog(body)
	if err != nil {
		return response{}, err
	}
	return s.commitOnce(r, body, http.StatusCreated, func(transaction pgx.Tx) (any, error) {
		return createLog(r.Context(), db.New(transaction), newLog, headerText(r, "X-Trace-Id"))
	})
}

func (s *server) patchLog(r *http.Request) (response, error) {
	body, err := readBody(r)
	if err != nil {
		return response{}, err
	}
	version, changes, err := parsePatch(body)
	if err != nil {
		return response{}, err
	}
	id, err := parseLogID(r.PathValue("id"))
	if err != nil {
		return response{}, err
	}
	return s.commitOnce(r, body, http.StatusOK, func(transaction pgx.Tx) (any, error) {
		return changeLog(
			r.Context(), db.New(transaction), id, version, changes, "PATCH", headerText(r, "X-Trace-Id"))
	})
}

func (s *server) removeLog(r *http.Request) (response, error) {
	version, err := strconv.ParseInt(r.URL.Query().Get("version"), 10, 32)
	if err != nil || version < 1 {
		return response{}, newProblem(http.StatusUnprocessableEntity, "delete needs ?version= as a positive integer")
	}
	id, err := parseLogID(r.PathValue("id"))
	if err != nil {
		return response{}, err
	}
	body, err := readBody(r)
	if err != nil {
		return response{}, err
	}
	return s.commitOnce(r, body, http.StatusOK, func(transaction pgx.Tx) (any, error) {
		traceID := headerText(r, "X-Trace-Id")
		record, err := deleteLog(r.Context(), db.New(transaction), id, int32(version), traceID)
		return map[string]any{
			"status": "DELETED", "record_id": record.ID, "version": record.Version, "trace_id": traceID,
		}, err
	})
}
