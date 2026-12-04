package ai

import (
	"context"
	"errors"
	"fmt"
	"strings"

	"google.golang.org/genai"
)

type Auditor interface {
	Audit(ctx context.Context, model, systemPrompt, userPrompt string) (AuditReport, error)
}

type geminiAuditor struct {
	client *genai.Client
}

func NewGeminiAuditor(ctx context.Context, apiKey string) (Auditor, error) {
	if strings.TrimSpace(apiKey) == "" {
		return nil, errors.New("GEMINI_API_KEY is required")
	}
	client, err := genai.NewClient(ctx, &genai.ClientConfig{
		APIKey:  apiKey,
		Backend: genai.BackendGeminiAPI,
	})
	if err != nil {
		return nil, fmt.Errorf("creating Gemini client: %w", err)
	}
	return &geminiAuditor{client: client}, nil
}

func (g *geminiAuditor) Audit(ctx context.Context, model, systemPrompt, userPrompt string) (AuditReport, error) {
	cfg := &genai.GenerateContentConfig{
		SystemInstruction: genai.NewContentFromText(systemPrompt, genai.RoleUser),
	}
	contents := []*genai.Content{
		genai.NewContentFromText(userPrompt, genai.RoleUser),
	}
	resp, err := g.client.Models.GenerateContent(ctx, model, contents, cfg)
	if err != nil {
		return AuditReport{}, fmt.Errorf("calling Gemini model %s: %w", model, err)
	}
	text := resp.Text()
	if strings.TrimSpace(text) == "" {
		return AuditReport{}, errors.New("Gemini returned an empty response")
	}
	return ParseAuditXML(text)
}
