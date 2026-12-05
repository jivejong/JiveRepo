package scanner_test

import (
	"context"
	"io"
	"os"
	"path/filepath"
	"slices"
	"testing"

	"worstplanever/internal/scanner"
)

type fakeRunner struct {
	run func(ctx context.Context, dir, name string, args ...string) ([]byte, []byte, int, error)
}

func (f fakeRunner) LookPath(file string) (string, error) {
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

	cases := []struct {
		name      string
		dir       string
		runner    fakeRunner
		wantTools []string
	}{
		{
			name: "R-002 both scanners",
			dir:  tfDir,
			runner: fakeRunner{run: func(_ context.Context, dir, name string, args ...string) ([]byte, []byte, int, error) {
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
	}

	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			got, err := scanner.Execute(context.Background(), tc.dir, tc.runner, io.Discard)
			if err != nil {
				t.Fatalf("unexpected err: %v", err)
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
