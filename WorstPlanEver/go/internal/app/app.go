package app

import (
	"context"
	"errors"
	"fmt"
	"io"
	"os"
	"strings"

	"worstplanever/internal/ai"
	"worstplanever/internal/normalizer"
	"worstplanever/internal/prompts"
	"worstplanever/internal/render"
	"worstplanever/internal/scanner"
)

const (
	ExitPass              = 0
	ExitThresholdBreached = 1
	ExitError             = 2

	maxAIFindings = 25
)

type AuditorFactory func(ctx context.Context, apiKey string) (ai.Auditor, error)

type Config struct {
	TargetPath string
	Mode       string
	Format     string
	FailOn     string
	DryRun     bool
	Model      string
}

func Run(ctx context.Context, cfg Config, stdout, stderr io.Writer, getenv func(string) string, runner scanner.Runner, newAuditor AuditorFactory) int {
	info, err := os.Stat(cfg.TargetPath)
	if err != nil {
		fmt.Fprintf(stderr, "error: invalid target path %s: %v\n", cfg.TargetPath, err)
		return ExitError
	}
	if !info.IsDir() {
		fmt.Fprintf(stderr, "error: target path %s is not a directory\n", cfg.TargetPath)
		return ExitError
	}
	outputs, err := scanner.Execute(ctx, cfg.TargetPath, runner, stderr)
	if err != nil {
		fmt.Fprintf(stderr, "error: %v\n", err)
		return ExitError
	}
	findings, err := normalizer.Normalize(cfg.TargetPath, outputs)
	if err != nil {
		fmt.Fprintf(stderr, "error: %v\n", err)
		return ExitError
	}
	if len(findings) == 0 {
		if err := render.RenderZeroFindings(stdout, cfg.Format, cfg.DryRun); err != nil {
			fmt.Fprintf(stderr, "error: rendering output: %v\n", err)
			return ExitError
		}
		return ExitPass
	}
	if cfg.DryRun {
		if err := render.RenderDryRun(stdout, cfg.Format, findings); err != nil {
			fmt.Fprintf(stderr, "error: rendering dry-run output: %v\n", err)
			return ExitError
		}
	} else if err := runAIAudit(ctx, cfg, findings, stdout, getenv, newAuditor); err != nil {
		fmt.Fprintf(stderr, "error: %v\n", err)
		return ExitError
	}
	if normalizer.ExceedsThreshold(findings, cfg.FailOn) {
		return ExitThresholdBreached
	}
	return ExitPass
}

func runAIAudit(ctx context.Context, cfg Config, findings []normalizer.NormalizedFinding, stdout io.Writer, getenv func(string) string, newAuditor AuditorFactory) error {
	apiKey := strings.TrimSpace(getenv("GEMINI_API_KEY"))
	if apiKey == "" {
		return errors.New("GEMINI_API_KEY is not set; set GEMINI_API_KEY or pass --dry-run")
	}
	systemPrompt, err := prompts.BuildSystemPrompt()
	if err != nil {
		return err
	}
	top, omitted := normalizer.CapForAI(findings, maxAIFindings)
	userPrompt, err := prompts.BuildUserPrompt(cfg.Mode, top, omitted)
	if err != nil {
		return err
	}
	auditor, err := newAuditor(ctx, apiKey)
	if err != nil {
		return err
	}
	report, err := auditor.Audit(ctx, cfg.Model, systemPrompt, userPrompt)
	if err != nil {
		return err
	}
	return render.RenderAuditReport(stdout, cfg.Format, report)
}
