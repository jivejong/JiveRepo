package prompts_test

import (
	"bytes"
	"encoding/xml"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"worstplanever/internal/normalizer"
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

func TestR012_R014_BuildUserPrompt(t *testing.T) {
	all := make([]normalizer.NormalizedFinding, 40)
	for i := range all {
		all[i] = normalizer.NormalizedFinding{
			SourceTool:  "trivy",
			RuleId:      fmt.Sprintf("RULE-%02d", i+1),
			Severity:    normalizer.SeverityHigh,
			FilePath:    "main.tf",
			StartLine:   i + 1,
			EndLine:     i + 1,
			Message:     "sample finding",
			CodeSnippet: "1: resource \"aws_s3_bucket\" \"b\" {}",
		}
	}
	top, omitted := normalizer.CapForAI(all, 25)

	cases := []struct {
		name        string
		mode        string
		findings    []normalizer.NormalizedFinding
		omitted     int
		wantErr     bool
		wantCount   int
		wantOmitted int
		wantInstr   string
	}{
		{"dev capped 40 to 25", "dev", top, omitted, false, 25, 15, "developer snark"},
		{"ci concise PR brief", "ci", top[:2], 0, false, 2, 0, "concise pull-request brief"},
		{"invalid mode", "bogus", top[:1], 0, true, 0, 0, ""},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			got, err := prompts.BuildUserPrompt(tc.mode, tc.findings, tc.omitted)
			if tc.wantErr {
				if err == nil {
					t.Fatal("expected error, got nil")
				}
				return
			}
			if err != nil {
				t.Fatalf("unexpected error: %v", err)
			}
			var parsed struct {
				XMLName         xml.Name   `xml:"audit_request"`
				Mode            string     `xml:"mode,attr"`
				Omitted         int        `xml:"omitted_findings_count,attr"`
				ModeInstruction string     `xml:"mode_instruction"`
				Findings        []struct{} `xml:"findings>finding"`
			}
			if err := xml.Unmarshal([]byte(got), &parsed); err != nil {
				t.Fatalf("invalid xml: %v\n%s", err, got)
			}
			if parsed.Mode != tc.mode || parsed.Omitted != tc.wantOmitted || len(parsed.Findings) != tc.wantCount {
				t.Fatalf("got mode=%q omitted=%d count=%d, want mode=%q omitted=%d count=%d",
					parsed.Mode, parsed.Omitted, len(parsed.Findings), tc.mode, tc.wantOmitted, tc.wantCount)
			}
			if !strings.Contains(parsed.ModeInstruction, tc.wantInstr) {
				t.Fatalf("instruction %q missing %q", parsed.ModeInstruction, tc.wantInstr)
			}
		})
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
