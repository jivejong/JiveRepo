package prompts_test

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"worstplanever/internal/prompts"
)

func TestR010_BuildSystemPrompt(t *testing.T) {
	got, err := prompts.BuildSystemPrompt()
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	checks := []string{
		`<system_prompt name="cbg_terraform_auditor">`,
		"<safety_guardrail>",
		"Roast the ARTIFACT",
		"never the person",
		"<terraform_audit>",
	}
	for _, want := range checks {
		if !strings.Contains(got, want) {
			t.Fatalf("system prompt missing %q", want)
		}
	}
	if strings.Contains(got, "<!-- Include prompts/methodologies/persona-core.md here -->") {
		t.Fatal("include marker was not replaced")
	}
}

func TestR010_EmbeddedAssetParity(t *testing.T) {
	sourceDir := filepath.Join("..", "..", "..", "prompts")
	if _, err := os.Stat(sourceDir); err != nil {
		t.Skipf("source prompts dir %s not present: %v", sourceDir, err)
	}
	for _, name := range []string{"persona-core.md", "terraform-auditor.xml"} {
		want, err := os.ReadFile(filepath.Join(sourceDir, name))
		if err != nil {
			t.Fatalf("reading source %s: %v", name, err)
		}
		got, err := os.ReadFile(filepath.Join("assets", name))
		if err != nil {
			t.Fatalf("reading synced %s: %v", name, err)
		}
		if !bytes.Equal(got, want) {
			t.Fatalf("synced %s differs from %s; run go generate ./internal/prompts/...", name, sourceDir)
		}
	}
	persona, err := os.ReadFile(filepath.Join(sourceDir, "persona-core.md"))
	if err != nil {
		t.Fatal(err)
	}
	systemPrompt, err := prompts.BuildSystemPrompt()
	if err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(systemPrompt, strings.TrimSpace(string(persona))) {
		t.Fatal("BuildSystemPrompt output does not contain source persona-core.md")
	}
}
