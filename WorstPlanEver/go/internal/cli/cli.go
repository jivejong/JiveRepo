package cli

import (
	"context"
	"fmt"
	"io"
	"slices"

	"github.com/spf13/cobra"

	"worstplanever/internal/app"
	"worstplanever/internal/scanner"
)

var (
	allowedModes   = []string{"dev", "ci"}
	allowedFormats = []string{"console", "markdown", "xml"}
	allowedFailOn  = []string{"critical", "high", "medium", "low", "none"}
)

func Execute(ctx context.Context, args []string, stdout, stderr io.Writer, getenv func(string) string, runner scanner.Runner, newAuditor app.AuditorFactory) int {
	exitCode := app.ExitPass
	root := newRootCommand(ctx, &exitCode, stdout, stderr, getenv, runner, newAuditor)
	root.SetOut(stdout)
	root.SetErr(stderr)
	root.SetArgs(args)

	if err := root.Execute(); err != nil {
		fmt.Fprintf(stderr, "error: %v\n", err)
		return app.ExitError
	}
	return exitCode
}

func newRootCommand(ctx context.Context, exitCode *int, stdout, stderr io.Writer, getenv func(string) string, runner scanner.Runner, newAuditor app.AuditorFactory) *cobra.Command {
	root := &cobra.Command{
		Use:           "WorstPlanEver",
		Short:         "Terraform static analysis and persona audit CLI",
		SilenceUsage:  true,
		SilenceErrors: true,
	}
	root.AddCommand(newAnalyzeCommand(ctx, exitCode, stdout, stderr, getenv, runner, newAuditor))
	return root
}

func newAnalyzeCommand(ctx context.Context, exitCode *int, stdout, stderr io.Writer, getenv func(string) string, runner scanner.Runner, newAuditor app.AuditorFactory) *cobra.Command {
	var cfg app.Config
	cmd := &cobra.Command{
		Use:   "analyze [path]",
		Short: "Analyze Terraform files in the target directory",
		Args:  cobra.MaximumNArgs(1),
		RunE: func(cmd *cobra.Command, args []string) error {
			cfg.TargetPath = "."
			if len(args) == 1 {
				cfg.TargetPath = args[0]
			}
			if err := validateConfig(cfg); err != nil {
				return err
			}
			*exitCode = app.Run(ctx, cfg, stdout, stderr, getenv, runner, newAuditor)
			return nil
		},
	}

	flags := cmd.Flags()
	flags.StringVar(&cfg.Mode, "mode", "dev", "commentary mode (dev|ci)")
	flags.StringVar(&cfg.Format, "format", "console", "output format (console|markdown|xml)")
	flags.StringVar(&cfg.FailOn, "fail-on", "high", "severity threshold (critical|high|medium|low|none)")
	flags.BoolVar(&cfg.DryRun, "dry-run", false, "output normalized findings without calling AI")
	flags.StringVar(&cfg.Model, "model", "gemini-3.1-flash-lite", "Gemini model ID")
	return cmd
}

func validateConfig(cfg app.Config) error {
	checks := []struct {
		flag    string
		value   string
		allowed []string
	}{
		{"--mode", cfg.Mode, allowedModes},
		{"--format", cfg.Format, allowedFormats},
		{"--fail-on", cfg.FailOn, allowedFailOn},
	}
	for _, check := range checks {
		if !slices.Contains(check.allowed, check.value) {
			return fmt.Errorf("invalid %s value %q: must be one of %v", check.flag, check.value, check.allowed)
		}
	}
	return nil
}
