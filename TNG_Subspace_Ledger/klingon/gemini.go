package main

import (
	"bytes"
	"context"
	"encoding/json/v2"
	"errors"
	"io"
	"maps"
	"math"
	"net/http"
	"net/http/httptrace"
	"os"
	"slices"
	"sync/atomic"
	"time"

	"klingon/db"
)

// Direct HTTPS synthesis with Gemini. Any unusable outcome becomes an upstream problem.

const (
	geminiModel          = "gemini-3.1-flash-lite"
	geminiDefaultBaseURL = "https://generativelanguage.googleapis.com"
	geminiTimeout        = 30 * time.Second
	maxOutputTokens      = 512
	createPrompt         = "Invent one Klingon battle log entry.\nBe brief; battle_epoch is a Unix time in seconds."
	escalationPrompt     = "Escalate this Klingon battle log: raise the stakes with a new threat_rating, " +
		"honor_status and battle_epoch. Be brief.\n"
)

var escalationProperties = map[string]any{
	"threat_rating": map[string]any{"type": "integer", "minimum": minThreat, "maximum": maxThreat},
	"honor_status":  map[string]any{"type": "string", "enum": honorStatuses},
	"battle_epoch":  map[string]any{"type": "integer"},
}

// The id is never requested: the service generates it.
var createProperties = func() map[string]any {
	properties := maps.Clone(escalationProperties)
	properties["sector"] = map[string]any{"type": "string", "maxLength": 40}
	properties["house_name"] = map[string]any{"type": "string", "maxLength": 40}
	return properties
}()

type synthesisMetrics struct {
	callMs, validationMs           float64
	promptTokens, completionTokens int
}

type synthesis[T any] struct {
	log     T
	metrics synthesisMetrics
}

type geminiReply struct {
	Candidates []struct {
		FinishReason string `json:"finishReason"`
		Content      struct {
			Parts []struct {
				Text *string `json:"text"`
			} `json:"parts"`
		} `json:"content"`
	} `json:"candidates"`
	UsageMetadata struct {
		PromptTokenCount     *int `json:"promptTokenCount"`
		CandidatesTokenCount *int `json:"candidatesTokenCount"`
	} `json:"usageMetadata"`
}

func millisecondsSince(start time.Time) float64 {
	return math.Round(float64(time.Since(start).Nanoseconds())/1e3) / 1e3
}

func synthesizeLog(ctx context.Context) (synthesis[db.InsertLogParams], error) {
	return synthesize(ctx, createPrompt, createProperties, func(text []byte) (db.InsertLogParams, error) {
		var fields logFields
		if err := decodeStrict(text, &fields); err != nil {
			return db.InsertLogParams{}, err
		}
		if fields.ID != nil {
			return db.InsertLogParams{}, errors.New("id was not requested")
		}
		return fields.newLog()
	})
}

func synthesizeEscalation(ctx context.Context, current db.BronzeKlingonLog) (synthesis[logChanges], error) {
	shownFields, err := json.Marshal(map[string]any{
		"sector":        current.Sector,
		"threat_rating": current.ThreatRating,
		"house_name":    current.HouseName,
		"honor_status":  current.HonorStatus,
		"battle_epoch":  current.BattleEpoch,
	}, json.Deterministic(true))
	if err != nil {
		return synthesis[logChanges]{}, err
	}
	prompt := escalationPrompt + string(shownFields)
	return synthesize(ctx, prompt, escalationProperties, func(text []byte) (logChanges, error) {
		var fields changeFields
		if err := decodeStrict(text, &fields); err != nil {
			return logChanges{}, err
		}
		changes, err := fields.changes()
		if err == nil && !changes.isComplete() {
			err = errors.New("threat_rating, honor_status and battle_epoch are required")
		}
		return changes, err
	})
}

func synthesize[T any](
	ctx context.Context, prompt string, properties map[string]any, accept func([]byte) (T, error),
) (synthesis[T], error) {
	var result synthesis[T]
	calledAt := time.Now()
	reply, err := postToGemini(ctx, prompt, properties)
	if err != nil {
		return result, err
	}
	result.metrics.callMs = millisecondsSince(calledAt)
	receivedAt := time.Now()
	text, parsed, err := parseReply(reply)
	if err != nil {
		return result, err
	}
	result.log, err = accept(text)
	if err != nil {
		return result, invalidPayload(err)
	}
	result.metrics.validationMs = millisecondsSince(receivedAt)
	result.metrics.promptTokens = *parsed.UsageMetadata.PromptTokenCount
	result.metrics.completionTokens = *parsed.UsageMetadata.CandidatesTokenCount
	return result, nil
}

func postToGemini(ctx context.Context, prompt string, properties map[string]any) ([]byte, error) {
	ctx, cancel := context.WithTimeout(ctx, geminiTimeout)
	defer cancel()
	var replied atomic.Bool
	ctx = httptrace.WithClientTrace(ctx, &httptrace.ClientTrace{
		GotFirstResponseByte: func() { replied.Store(true) },
	})
	request, err := buildRequest(ctx, prompt, properties)
	if err != nil {
		return nil, err
	}
	reply, err := http.DefaultClient.Do(request)
	if err != nil {
		return nil, transportFailure(ctx, err, replied.Load())
	}
	defer reply.Body.Close()
	if code := reply.StatusCode; code/100 != 2 {
		status := http.StatusBadGateway
		if code == http.StatusTooManyRequests || code == http.StatusServiceUnavailable {
			status = http.StatusServiceUnavailable
		}
		return nil, newProblem(status, "Gemini %s returned HTTP %d", geminiModel, code)
	}
	body, err := io.ReadAll(reply.Body)
	if err != nil {
		return nil, transportFailure(ctx, err, true)
	}
	return body, nil
}

func transportFailure(ctx context.Context, cause error, replied bool) error {
	if errors.Is(ctx.Err(), context.DeadlineExceeded) {
		return newProblem(http.StatusServiceUnavailable, "Gemini %s timed out", geminiModel)
	}
	if replied {
		return newProblem(http.StatusBadGateway, "Gemini %s sent a broken HTTP reply: %v", geminiModel, cause)
	}
	return newProblem(http.StatusServiceUnavailable, "Gemini %s is unreachable: %v", geminiModel, cause)
}

func buildRequest(ctx context.Context, prompt string, properties map[string]any) (*http.Request, error) {
	body, err := json.Marshal(map[string]any{
		"contents": []any{map[string]any{"parts": []any{map[string]any{"text": prompt}}}},
		"generationConfig": map[string]any{
			"maxOutputTokens":  maxOutputTokens,
			"thinkingConfig":   map[string]any{"thinkingLevel": "minimal"},
			"responseMimeType": "application/json",
			"responseJsonSchema": map[string]any{
				"type": "object", "properties": properties, "required": slices.Sorted(maps.Keys(properties)),
			},
		},
	})
	if err != nil {
		return nil, err
	}
	baseURL := os.Getenv("GEMINI_API_BASE_URL")
	if baseURL == "" {
		baseURL = geminiDefaultBaseURL
	}
	url := baseURL + "/v1beta/models/" + geminiModel + ":generateContent"
	request, err := http.NewRequestWithContext(ctx, http.MethodPost, url, bytes.NewReader(body))
	if err != nil {
		return nil, err
	}
	request.Header.Set("Content-Type", "application/json")
	request.Header.Set("x-goog-api-key", os.Getenv("GEMINI_API_KEY"))
	return request, nil
}

// parseReply returns the synthesized text of a finished reply that reports its token counts.
func parseReply(body []byte) ([]byte, geminiReply, error) {
	var reply geminiReply
	if err := json.Unmarshal(body, &reply); err != nil {
		return nil, reply, invalidPayload(err)
	}
	if len(reply.Candidates) == 0 {
		return nil, reply, invalidPayload(errors.New("no candidates"))
	}
	candidate := reply.Candidates[0]
	if candidate.FinishReason != "STOP" {
		return nil, reply, newProblem(
			http.StatusBadGateway, "Gemini %s did not finish: finishReason %q", geminiModel, candidate.FinishReason)
	}
	if len(candidate.Content.Parts) == 0 || candidate.Content.Parts[0].Text == nil {
		return nil, reply, invalidPayload(errors.New("no content"))
	}
	if reply.UsageMetadata.PromptTokenCount == nil || reply.UsageMetadata.CandidatesTokenCount == nil {
		return nil, reply, invalidPayload(errors.New("no token counts"))
	}
	return []byte(*candidate.Content.Parts[0].Text), reply, nil
}

func invalidPayload(cause error) error {
	return newProblem(http.StatusBadGateway, "Gemini %s returned an invalid payload: %v", geminiModel, cause)
}
