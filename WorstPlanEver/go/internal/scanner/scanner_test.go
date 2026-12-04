package scanner_test

import (
	"bytes"
	"context"
	"errors"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"
	"time"

	"worstplanever/internal/scanner"
)

type fakeRunner struct {
	missing map[string]bool
	run     func(ctx context.Context, dir, name string, args ...string) ([]byte, []byte, int, error)
}

func (f fakeRunner) LookPath(file string) (string, error) {
	if f.missing[file] {
		return "", errors.New("not found")
	}
	return "/usr/bin/" + file, nil
}

func (f fakeRunner) Run(ctx context.Context, dir, name string, args ...string) ([]byte, []byte, int, error) {
	return f.run(ctx, dir, name, args...)
}

func TestR002_R003_R004_Execute(t *testing.T) {
	tfDir := t.TempDir()
	if err := os.WriteFile(filepath.Join(tfDir, "main.tf"), []byte(`resource "null_resource" "x" {}`), 0o600); err != nil {
		t.Fatal(err)
	}
	emptyDir := t.TempDir()

	cases := []struct {
		name      string
		dir       string
		timeout   time.Duration
		runner    fakeRunner
		wantTools []string
		wantWarn  string
		wantErr   string
		wantDL    bool
	}{
		{
			name: "R-002 both scanners",
			dir:  tfDir,
			runner: fakeRunner{run: func(ctx context.Context, dir, name string, args ...string) ([]byte, []byte, int, error) {
				if dl, ok := ctx.Deadline(); !ok || time.Until(dl) > scanner.DefaultTimeout {
					t.Errorf("unexpected context deadline: ok=%v", ok)
				}
				if name == "tflint" && (dir != tfDir || !slices.Equal(args, []string{"--format=sarif"})) {
					t.Errorf("unexpected tflint invocation: dir=%q args=%v", dir, args)
				}
				if name == "trivy" && (dir != "" || !slices.Equal(args, []string{"config", "--format", "sarif", tfDir})) {
					t.Errorf("unexpected trivy invocation: dir=%q args=%v", dir, args)
				}
				return []byte(`{"runs":[]}`), nil, 0, nil
			}},
			wantTools: []string{"tflint", "trivy"},
		},
		{
			name: "R-002 zero tf files",
			dir:  emptyDir,
			runner: fakeRunner{run: func(context.Context, string, string, ...string) ([]byte, []byte, int, error) {
				t.Fatal("runner should not execute with zero .tf files")
				return nil, nil, 0, nil
			}},
		},
		{
			name:    "R-003 one scanner missing",
			dir:     tfDir,
			runner:  fakeRunner{missing: map[string]bool{"tflint": true}, run: func(context.Context, string, string, ...string) ([]byte, []byte, int, error) { return []byte("{}"), nil, 0, nil }},
			wantTools: []string{"trivy"},
			wantWarn:  "tflint",
		},
		{
			name:    "R-003 zero scanners",
			dir:     emptyDir,
			runner:  fakeRunner{missing: map[string]bool{"tflint": true, "trivy": true}},
			wantErr: "no configured scanners",
		},
		{
			name: "R-004 tflint exit 2 valid",
			dir:  tfDir,
			runner: fakeRunner{run: func(_ context.Context, _ string, name string, _ ...string) ([]byte, []byte, int, error) {
				if name == "tflint" {
					return []byte(`{"runs":[]}`), nil, 2, nil
				}
				return []byte(`{"runs":[]}`), nil, 0, nil
			}},
			wantTools: []string{"tflint", "trivy"},
		},
		{
			name: "R-004 tflint fatal exit 1",
			dir:  tfDir,
			runner: fakeRunner{run: func(_ context.Context, _ string, name string, _ ...string) ([]byte, []byte, int, error) {
				if name == "tflint" {
					return nil, []byte("plugin error"), 1, nil
				}
				return []byte("{}"), nil, 0, nil
			}},
			wantErr: "plugin error",
		},
		{
			name: "R-004 trivy fatal exit 1",
			dir:  tfDir,
			runner: fakeRunner{run: func(_ context.Context, _ string, name string, _ ...string) ([]byte, []byte, int, error) {
				if name == "trivy" {
					return nil, []byte("trivy crash"), 1, nil
				}
				return []byte("{}"), nil, 0, nil
			}},
			wantErr: "trivy crash",
		},
		{
			name:    "R-004 timeout",
			dir:     tfDir,
			timeout: 20 * time.Millisecond,
			runner: fakeRunner{run: func(ctx context.Context, _ string, _ string, _ ...string) ([]byte, []byte, int, error) {
				<-ctx.Done()
				return nil, nil, -1, ctx.Err()
			}},
			wantDL: true,
		},
	}

	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			ctx := context.Background()
			if tc.timeout > 0 {
				var cancel context.CancelFunc
				ctx, cancel = context.WithTimeout(ctx, tc.timeout)
				defer cancel()
			}
			var stderr bytes.Buffer
			got, err := scanner.Execute(ctx, tc.dir, tc.runner, &stderr)
			if tc.wantDL {
				if !errors.Is(err, context.DeadlineExceeded) {
					t.Fatalf("got err %v, want DeadlineExceeded", err)
				}
				return
			}
			if tc.wantErr != "" {
				if err == nil || !strings.Contains(err.Error(), tc.wantErr) {
					t.Fatalf("got err %v, want substring %q", err, tc.wantErr)
				}
				return
			}
			if err != nil {
				t.Fatalf("unexpected err: %v", err)
			}
			if tc.wantWarn != "" && !strings.Contains(stderr.String(), tc.wantWarn) {
				t.Fatalf("stderr %q does not contain warning %q", stderr.String(), tc.wantWarn)
			}
			var gotTools []string
			for _, out := range got {
				gotTools = append(gotTools, out.Tool)
			}
			if !slices.Equal(gotTools, tc.wantTools) {
				t.Fatalf("got tools %v, want %v", gotTools, tc.wantTools)
			}
		})
	}
}
