package main

import (
	"encoding/json/jsontext"
	"net/http"
	"strings"
	"time"

	"github.com/jackc/pgx/v5"

	"klingon/db"
)

const traceRuntime = "go/net-http"

type planNode struct {
	Node             string         `json:"node"`
	DurationMs       float64        `json:"duration_ms"`
	PromptTokens     *int           `json:"prompt_tokens,omitzero"`
	CompletionTokens *int           `json:"completion_tokens,omitzero"`
	MaxOutputTokens  int            `json:"max_output_tokens,omitzero"`
	QueryPlan        jsontext.Value `json:"query_plan,omitzero"`
	Status           string         `json:"status,omitzero"`
}

// simulation holds what one simulated request has measured by the time it writes.
type simulation struct {
	traceID   string
	startedAt time.Time
	metrics   synthesisMetrics
}

func (s *server) simulateCreate(r *http.Request) (response, error) {
	startedAt := time.Now()
	explaining, err := parseExplain(r)
	if err != nil {
		return response{}, err
	}
	body, err := readBody(r)
	if err != nil {
		return response{}, err
	}
	replay, found, err := findReplay(r.Context(), db.New(s.pool), r, body)
	if found || err != nil {
		return replay, err
	}
	synthesized, err := synthesizeLog(r.Context())
	if err != nil {
		return response{}, err
	}
	run := simulation{headerText(r, "X-Trace-Id"), startedAt, synthesized.metrics}
	return s.commitOnce(r, body, http.StatusCreated, func(transaction pgx.Tx) (any, error) {
		persistingSince := time.Now()
		var queryPlan jsontext.Value
		if explaining {
			newLog := synthesized.log
			plan, err := explain(r.Context(), transaction, db.InsertLog, newLog.ID, newLog.Sector,
				newLog.ThreatRating, newLog.HouseName, newLog.HonorStatus, newLog.BattleEpoch)
			if err != nil {
				return nil, err
			}
			queryPlan = plan
		}
		record, err := createLog(r.Context(), db.New(transaction), synthesized.log, run.traceID)
		return run.trace("CREATED", record, persistingSince, queryPlan), err
	})
}

type escalationRequest struct {
	explaining bool
	body       []byte
	id         string
	version    int32
}

func readEscalation(r *http.Request) (escalationRequest, error) {
	var request escalationRequest
	var err error
	if request.explaining, err = parseExplain(r); err != nil {
		return request, err
	}
	if request.body, err = readBody(r); err != nil {
		return request, err
	}
	if request.version, err = parseVersioned(request.body); err != nil {
		return request, err
	}
	request.id, err = parseLogID(r.PathValue("id"))
	return request, err
}

func (s *server) simulateEscalation(r *http.Request) (response, error) {
	startedAt := time.Now()
	request, err := readEscalation(r)
	if err != nil {
		return response{}, err
	}
	replay, found, err := findReplay(r.Context(), db.New(s.pool), r, request.body)
	if found || err != nil {
		return replay, err
	}
	synthesized, err := s.synthesizeCurrent(r, request.id, request.version)
	if err != nil {
		return response{}, err
	}
	run := simulation{headerText(r, "X-Trace-Id"), startedAt, synthesized.metrics}
	return s.commitOnce(r, request.body, http.StatusOK, func(transaction pgx.Tx) (any, error) {
		persistingSince := time.Now()
		var queryPlan jsontext.Value
		if request.explaining {
			changes := synthesized.log
			plan, err := explain(r.Context(), transaction, db.UpdateLog, changes.ThreatRating,
				changes.HonorStatus, changes.BattleEpoch, request.id, request.version)
			if err != nil {
				return nil, err
			}
			queryPlan = plan
		}
		record, err := changeLog(r.Context(), db.New(transaction), request.id, request.version,
			synthesized.log, "ESCALATE", run.traceID)
		return run.trace("ESCALATED", record, persistingSince, queryPlan), err
	})
}

// synthesizeCurrent checks the log first, so a doomed request spends no tokens.
func (s *server) synthesizeCurrent(r *http.Request, id string, version int32) (synthesis[logChanges], error) {
	current, err := fetchLog(r.Context(), db.New(s.pool), id)
	if err != nil {
		return synthesis[logChanges]{}, err
	}
	if current.Version != version {
		return synthesis[logChanges]{}, staleVersion(current, version)
	}
	return synthesizeEscalation(r.Context(), current)
}

func (run simulation) trace(
	status string, record db.BronzeKlingonLog, persistingSince time.Time, queryPlan jsontext.Value,
) map[string]any {
	persistence := planNode{Node: "3_DB_TRANSACTION", DurationMs: millisecondsSince(persistingSince), QueryPlan: queryPlan}
	return map[string]any{
		"trace_id":          run.traceID,
		"faction":           faction,
		"runtime":           traceRuntime,
		"total_duration_ms": millisecondsSince(run.startedAt),
		"outcome": map[string]any{
			"status": status, "record_id": record.ID, "version": record.Version, "record": record,
		},
		"plan_nodes": []planNode{
			{
				Node:             "1_LLM_SYNTHESIS",
				DurationMs:       run.metrics.callMs,
				PromptTokens:     &run.metrics.promptTokens,
				CompletionTokens: &run.metrics.completionTokens,
				MaxOutputTokens:  maxOutputTokens,
			},
			{Node: "2_TYPE_BOUNDARY", DurationMs: run.metrics.validationMs},
			persistence,
			// Assimilation is operator-triggered, so queuing does no work here.
			{Node: "4_BORG_ASSIMILATION", Status: "QUEUED_FOR_MANUAL_BATCH"},
		},
	}
}

func parseExplain(r *http.Request) (bool, error) {
	if !r.URL.Query().Has("explain") {
		return false, nil
	}
	value := r.URL.Query().Get("explain")
	if strings.EqualFold(value, "true") || strings.EqualFold(value, "false") {
		return strings.EqualFold(value, "true"), nil
	}
	return false, newProblem(http.StatusUnprocessableEntity, "explain must be true or false")
}
