package app_test

import (
	"bytes"
	"context"
	"errors"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"worstplanever/internal/ai"
	"worstplanever/internal/app"
)

type stubRunner struct {
	missing map[string]bool
	run     func(ctx context.Context, dir, name string, args ...string) ([]byte, []byte, int, error)
}

func (s stubRunner) LookPath(file string) (string, error) {
	if s.missing[file] {
		return "", errors.New("not found")
	}
	return "/usr/bin/" + file, nil
}

func (s stubRunner) Run(ctx context.Context, dir, name string, args ...string) ([]byte, []byte, int, error) {
	if s.run != nil {
		return s.run(ctx, dir, name, args...)
	}
	return []byte("{}"), nil, 0, nil
}

type stubAuditor struct {
	calls      *int
	lastSystem *string
	report     ai.AuditReport
}

func (s stubAuditor) Audit(_ context.Context, _ string, systemPrompt, _ string) (ai.AuditReport, error) {
	*s.calls++
	if s.lastSystem != nil {
		*s.lastSystem = systemPrompt
	}
	return s.report, nil
}

func stubEnv(key string) func(string) string {
	return func(name string) string {
		if name == "GEMINI_API_KEY" {
			return key
		}
		return ""
	}
}

func noopFactory(calls *int) app.AuditorFactory {
	return func(context.Context, string) (ai.Auditor, error) {
		*calls++
		return stubAuditor{calls: calls}, nil
	}
}

func TestR002_R003_R004_ScannerOrchestration(t *testing.T) {
	emptyDir := t.TempDir()
	tfDir := t.TempDir()
	if err := os.WriteFile(filepath.Join(tfDir, "main.tf"), []byte(""), 0o600); err != nil {
		t.Fatal(err)
	}

	cases := []struct {
		name     string
		dir      string
		runner   stubRunner
		wantCode int
		wantStd  string
	}{
		{"R-003 zero scanners", emptyDir, stubRunner{missing: map[string]bool{"tflint": true, "trivy": true}}, app.ExitError, "no configured scanners"},
		{"R-002 zero tf files", emptyDir, stubRunner{}, app.ExitPass, ""},
		{"R-003 one scanner missing", tfDir, stubRunner{missing: map[string]bool{"trivy": true}}, app.ExitPass, "trivy"},
		{"R-004 fatal scanner", tfDir, stubRunner{run: func(context.Context, string, string, ...string) ([]byte, []byte, int, error) { return nil, []byte("fatal boom"), 1, nil }}, app.ExitError, "fatal boom"},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			var stdout, stderr bytes.Buffer
			var calls int
			got := app.Run(context.Background(), app.Config{TargetPath: tc.dir}, &stdout, &stderr, stubEnv(""), tc.runner, noopFactory(&calls))
			if got != tc.wantCode {
				t.Fatalf("got exit %d, want %d (stderr: %s)", got, tc.wantCode, stderr.String())
			}
			if tc.wantStd != "" && !strings.Contains(stderr.String(), tc.wantStd) {
				t.Fatalf("stderr %q does not contain %q", stderr.String(), tc.wantStd)
			}
		})
	}
}

func TestR011_SeverityExitGating(t *testing.T) {
	tfDir := t.TempDir()
	if err := os.WriteFile(filepath.Join(tfDir, "main.tf"), []byte(""), 0o600); err != nil {
		t.Fatal(err)
	}
	cases := []struct {
		name     string
		sarif    string
		failOn   string
		wantCode int
	}{
		{"high triggers high", `{"runs":[{"results":[{"ruleId":"r1","level":"error","message":{"text":"bad"}}]}]}`, "high", app.ExitThresholdBreached},
		{"low passes high", `{"runs":[{"results":[{"ruleId":"r2","level":"note","message":{"text":"info"}}]}]}`, "high", app.ExitPass},
		{"critical passes none", `{"runs":[{"tool":{"driver":{"rules":[{"id":"r3","properties":{"tags":["CRITICAL"]}}]}},"results":[{"ruleId":"r3","message":{"text":"crit"}}]}]}`, "none", app.ExitPass},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			var stdout, stderr bytes.Buffer
			var calls int
			runner := stubRunner{run: func(context.Context, string, string, ...string) ([]byte, []byte, int, error) {
				return []byte(tc.sarif), nil, 0, nil
			}}
			cfg := app.Config{TargetPath: tfDir, Mode: "dev", Format: "console", FailOn: tc.failOn}
			factory := func(context.Context, string) (ai.Auditor, error) {
				return stubAuditor{calls: &calls, report: ai.AuditReport{OpeningRoast: "ok", Verdict: ai.Verdict{Pass: true, Text: "PASS"}}}, nil
			}
			got := app.Run(context.Background(), cfg, &stdout, &stderr, stubEnv("test-key"), runner, factory)
			if got != tc.wantCode {
				t.Fatalf("got exit %d, want %d (stderr: %s)", got, tc.wantCode, stderr.String())
			}
		})
	}
}

func TestR007_R009_R013_DryRunAndZeroFindings(t *testing.T) {
	emptyDir := t.TempDir()
	tfDir := t.TempDir()
	if err := os.WriteFile(filepath.Join(tfDir, "main.tf"), []byte("resource \"aws_s3_bucket\" \"b\" {}\n"), 0o600); err != nil {
		t.Fatal(err)
	}

	highSarif := `{"runs":[{"results":[{"ruleId":"r-high","level":"error","message":{"text":"bad"},"locations":[{"physicalLocation":{"artifactLocation":{"uri":"main.tf"},"region":{"startLine":1}}}]}]}]}`

	cases := []struct {
		name     string
		dir      string
		sarif    string
		cfg      app.Config
		wantCode int
		wantOut  string
	}{
		{"R-009 zero findings console", emptyDir, "", app.Config{Format: "console"}, app.ExitPass, "PASS"},
		{"R-007 dry-run console breach", tfDir, highSarif, app.Config{Format: "console", FailOn: "high", DryRun: true}, app.ExitThresholdBreached, "r-high"},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			var stdout, stderr bytes.Buffer
			var calls int
			cfg := tc.cfg
			cfg.TargetPath = tc.dir
			runner := stubRunner{run: func(context.Context, string, string, ...string) ([]byte, []byte, int, error) {
				if tc.sarif == "" {
					return []byte("{}"), nil, 0, nil
				}
				return []byte(tc.sarif), nil, 0, nil
			}}
			got := app.Run(context.Background(), cfg, &stdout, &stderr, stubEnv(""), runner, noopFactory(&calls))
			if got != tc.wantCode {
				t.Fatalf("got exit %d, want %d (stderr: %s)", got, tc.wantCode, stderr.String())
			}
			if calls != 0 {
				t.Fatalf("expected 0 AI calls, got %d", calls)
			}
			if !strings.Contains(stdout.String(), tc.wantOut) {
				t.Fatalf("stdout %q missing %q", stdout.String(), tc.wantOut)
			}
		})
	}
}

func TestR008_R013_LiveAuditPipeline(t *testing.T) {
	tfDir := t.TempDir()
	if err := os.WriteFile(filepath.Join(tfDir, "main.tf"), []byte("resource \"aws_s3_bucket\" \"b\" {}\n"), 0o600); err != nil {
		t.Fatal(err)
	}
	highSarif := `{"runs":[{"results":[{"ruleId":"r-high","level":"error","message":{"text":"bad"},"locations":[{"physicalLocation":{"artifactLocation":{"uri":"main.tf"},"region":{"startLine":1}}}]}]}]}`
	sampleReport := ai.AuditReport{
		OpeningRoast: "Worst. Bucket. Ever.",
		Findings: []ai.AuditFinding{
			{RuleID: "r-high", File: "main.tf", Line: 1, CBGRoast: "Public bucket.", RecommendedFix: "acl = \"private\""},
		},
		Verdict: ai.Verdict{Pass: false, Text: "FAIL"},
	}

	cases := []struct {
		name      string
		apiKey    string
		wantCode  int
		wantCalls int
		wantOut   string
		wantErr   string
	}{
		{"R-008 missing api key", "", app.ExitError, 0, "", "GEMINI_API_KEY"},
		{"R-008 live console breach", "test-key", app.ExitThresholdBreached, 1, "Worst. Bucket. Ever.", ""},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			var stdout, stderr bytes.Buffer
			var calls int
			var systemPrompt string
			runner := stubRunner{run: func(context.Context, string, string, ...string) ([]byte, []byte, int, error) {
				return []byte(highSarif), nil, 0, nil
			}}
			factory := func(context.Context, string) (ai.Auditor, error) {
				return stubAuditor{calls: &calls, lastSystem: &systemPrompt, report: sampleReport}, nil
			}
			cfg := app.Config{TargetPath: tfDir, Mode: "dev", Format: "console", FailOn: "high", Model: "gemini-3.1-flash-lite"}
			got := app.Run(context.Background(), cfg, &stdout, &stderr, stubEnv(tc.apiKey), runner, factory)
			if got != tc.wantCode || calls != tc.wantCalls {
				t.Fatalf("got code=%d calls=%d, want code=%d calls=%d (stderr: %s)", got, calls, tc.wantCode, tc.wantCalls, stderr.String())
			}
			if tc.wantOut != "" && !strings.Contains(stdout.String(), tc.wantOut) {
				t.Fatalf("stdout %q missing %q", stdout.String(), tc.wantOut)
			}
			if tc.wantErr != "" && !strings.Contains(stderr.String(), tc.wantErr) {
				t.Fatalf("stderr %q missing %q", stderr.String(), tc.wantErr)
			}
			if tc.wantCalls == 1 && !strings.Contains(systemPrompt, "<safety_guardrail>") {
				t.Fatal("system prompt missing <safety_guardrail>")
			}
		})
	}
}
