package scanner

import (
	"bytes"
	"context"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"os/exec"
	"path/filepath"
	"slices"
	"strings"
	"time"

	"golang.org/x/sync/errgroup"
)

const DefaultTimeout = 60 * time.Second

type Runner interface {
	LookPath(file string) (string, error)
	Run(ctx context.Context, dir, name string, args ...string) (stdout, stderr []byte, exitCode int, err error)
}

type ExecRunner struct{}

func (ExecRunner) LookPath(file string) (string, error) {
	return exec.LookPath(file)
}

func (ExecRunner) Run(ctx context.Context, dir, name string, args ...string) ([]byte, []byte, int, error) {
	cmd := exec.CommandContext(ctx, name, args...)
	cmd.Dir = dir
	var stdout, stderr bytes.Buffer
	cmd.Stdout = &stdout
	cmd.Stderr = &stderr

	err := cmd.Run()
	if err == nil {
		return stdout.Bytes(), stderr.Bytes(), 0, nil
	}
	exitCode := -1
	var exitErr *exec.ExitError
	if errors.As(err, &exitErr) {
		exitCode = exitErr.ExitCode()
	}
	if ctx.Err() != nil {
		return stdout.Bytes(), stderr.Bytes(), exitCode, ctx.Err()
	}
	if exitCode != -1 {
		return stdout.Bytes(), stderr.Bytes(), exitCode, nil
	}
	return stdout.Bytes(), stderr.Bytes(), -1, err
}

type RawOutput struct {
	Tool      string
	SarifJSON []byte
}

type scannerSpec struct {
	name           string
	validExitCodes []int
	buildArgs      func(targetDir string) (dir string, args []string)
}

var defaultScanners = []scannerSpec{
	{
		name:           "tflint",
		validExitCodes: []int{0, 2},
		buildArgs: func(targetDir string) (string, []string) {
			return targetDir, []string{"--format=sarif"}
		},
	},
	{
		name:           "trivy",
		validExitCodes: []int{0},
		buildArgs: func(targetDir string) (string, []string) {
			return "", []string{"config", "--format", "sarif", targetDir}
		},
	},
}

func Execute(ctx context.Context, targetDir string, runner Runner, stderr io.Writer) ([]RawOutput, error) {
	available, err := findAvailableScanners(runner, stderr)
	if err != nil {
		return nil, err
	}
	hasTF, err := hasTerraformFiles(targetDir)
	if err != nil {
		return nil, fmt.Errorf("scanning %s for .tf files: %w", targetDir, err)
	}
	if !hasTF {
		return nil, nil
	}

	runCtx, cancel := context.WithTimeout(ctx, DefaultTimeout)
	defer cancel()

	g, gCtx := errgroup.WithContext(runCtx)
	outputs := make([]RawOutput, len(available))
	for i, spec := range available {
		g.Go(func() error {
			out, err := runScanner(gCtx, spec, targetDir, runner)
			if err != nil {
				return err
			}
			outputs[i] = out
			return nil
		})
	}
	if err := g.Wait(); err != nil {
		return nil, err
	}
	return outputs, nil
}

func findAvailableScanners(runner Runner, stderr io.Writer) ([]scannerSpec, error) {
	var available []scannerSpec
	var missing []string
	for _, spec := range defaultScanners {
		if _, err := runner.LookPath(spec.name); err != nil {
			missing = append(missing, spec.name)
			continue
		}
		available = append(available, spec)
	}
	if len(available) == 0 {
		return nil, errors.New("no configured scanners found on PATH (tflint, trivy)")
	}
	for _, name := range missing {
		fmt.Fprintf(stderr, "warning: scanner %s not found on PATH; continuing with remaining scanners\n", name)
	}
	return available, nil
}

func hasTerraformFiles(targetDir string) (bool, error) {
	found := false
	err := filepath.WalkDir(targetDir, func(_ string, d fs.DirEntry, err error) error {
		if err != nil {
			return err
		}
		if !d.IsDir() && filepath.Ext(d.Name()) == ".tf" {
			found = true
			return filepath.SkipAll
		}
		return nil
	})
	return found, err
}

func runScanner(ctx context.Context, spec scannerSpec, targetDir string, runner Runner) (RawOutput, error) {
	dir, args := spec.buildArgs(targetDir)
	out, errOut, code, err := runner.Run(ctx, dir, spec.name, args...)
	if err != nil {
		return RawOutput{}, fmt.Errorf("%s failed: %w%s", spec.name, err, formatStderr(errOut))
	}
	if !slices.Contains(spec.validExitCodes, code) {
		return RawOutput{}, fmt.Errorf("%s exited with code %d%s", spec.name, code, formatStderr(errOut))
	}
	return RawOutput{Tool: spec.name, SarifJSON: out}, nil
}

func formatStderr(errOut []byte) string {
	trimmed := strings.TrimSpace(string(errOut))
	if trimmed == "" {
		return ""
	}
	return ": " + trimmed
}
