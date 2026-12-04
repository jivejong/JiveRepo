package main

import (
	"context"
	"os"

	"worstplanever/internal/ai"
	"worstplanever/internal/cli"
	"worstplanever/internal/scanner"
)

func main() {
	os.Exit(cli.Execute(context.Background(), os.Args[1:], os.Stdout, os.Stderr, os.Getenv, scanner.ExecRunner{}, ai.NewGeminiAuditor))
}
