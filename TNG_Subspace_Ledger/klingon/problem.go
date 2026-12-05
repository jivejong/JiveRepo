package main

import (
	"encoding/json/jsontext"
	"encoding/json/v2"
	"errors"
	"fmt"
	"log"
	"net/http"
)

// problem is a failure that is returned to the caller as RFC 9457 problem details.
type problem struct {
	status int
	detail string
}

func (p *problem) Error() string { return p.detail }

func newProblem(status int, format string, arguments ...any) error {
	return &problem{status, fmt.Sprintf(format, arguments...)}
}

type response struct {
	status int
	body   jsontext.Value
}

func jsonResponse(status int, value any) (response, error) {
	body, err := json.Marshal(value)
	return response{status, body}, err
}

// handle adapts a handler that returns its outcome, so every failure is reported in one place.
func handle(serve func(*http.Request) (response, error)) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		result, err := serve(r)
		contentType := "application/json"
		if err != nil {
			contentType = "application/problem+json"
			result, err = problemResponse(r, err)
		}
		if err != nil {
			log.Printf("%s %q: %v", r.Method, r.URL.Path, err)
			http.Error(w, http.StatusText(http.StatusInternalServerError), http.StatusInternalServerError)
			return
		}
		w.Header().Set("Content-Type", contentType)
		w.WriteHeader(result.status)
		if _, err := w.Write(result.body); err != nil {
			log.Printf("%s %q: %v", r.Method, r.URL.Path, err)
		}
	})
}

// problemResponse hands back any failure that is not a problem, to be reported as an internal error.
func problemResponse(r *http.Request, failure error) (response, error) {
	var known *problem
	if !errors.As(failure, &known) {
		return response{}, failure
	}
	title := http.StatusText(known.status)
	// RFC 9110 renamed 422, and net/http still reports the old phrase.
	if known.status == http.StatusUnprocessableEntity {
		title = "Unprocessable Content"
	}
	return jsonResponse(known.status, map[string]any{
		"type":     "about:blank",
		"title":    title,
		"status":   known.status,
		"detail":   known.detail,
		"trace_id": headerText(r, "X-Trace-Id"),
	})
}
