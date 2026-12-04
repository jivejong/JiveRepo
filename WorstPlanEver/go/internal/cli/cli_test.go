package cli_test

import (
	"bytes"
	"context"
	"path/filepath"
	"strings"
	"testing"

	"worstplanever/internal/ai"
	"worstplanever/internal/app"
	"worstplanever/internal/cli"
)

type stubRunner struct{}

func (stubRunner) LookPath(file string) (string, error) { return "/usr/bin/" + file, nil }
func (stubRunner) Run(context.Context, string, string, ...string) ([]byte, []byte, int, error) {
	return []byte("{}"), nil, 0, nil
}

func TestR001_R011_R012_R013_CLIValidation(t *testing.T) {
	validDir := t.TempDir()
	missingDir := filepath.Join(validDir, "does-not-exist")

	cases := []struct {
		name     string
		args     []string
		wantCode int
		wantErr  string
	}{
		{"R-001 missing path", []string{"analyze", missingDir}, app.ExitError, missingDir},
		{"R-011 invalid fail-on", []string{"analyze", validDir, "--fail-on", "bogus"}, app.ExitError, "--fail-on"},
		{"R-012 invalid mode", []string{"analyze", validDir, "--mode", "bogus"}, app.ExitError, "--mode"},
		{"R-013 invalid format", []string{"analyze", validDir, "--format", "bogus"}, app.ExitError, "--format"},
		{"valid defaults", []string{"analyze", validDir}, app.ExitPass, ""},
		{"valid explicit flags", []string{"analyze", validDir, "--mode", "ci", "--format", "markdown", "--fail-on", "none", "--dry-run", "--model", "gemini-3.1-flash-lite"}, app.ExitPass, ""},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			var stdout, stderr bytes.Buffer
			got := cli.Execute(context.Background(), tc.args, &stdout, &stderr, func(string) string { return "" }, stubRunner{}, func(context.Context, string) (ai.Auditor, error) { return nil, nil })
			if got != tc.wantCode {
				t.Fatalf("got exit %d, want %d (stderr: %s)", got, tc.wantCode, stderr.String())
			}
			if tc.wantErr != "" && !strings.Contains(stderr.String(), tc.wantErr) {
				t.Fatalf("stderr %q does not contain %q", stderr.String(), tc.wantErr)
			}
		})
	}
}
