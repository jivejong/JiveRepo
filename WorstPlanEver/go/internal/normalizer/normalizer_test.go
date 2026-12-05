package normalizer_test

import (
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"worstplanever/internal/normalizer"
	"worstplanever/internal/scanner"
)

func TestR005_NormalizeAndDedup(t *testing.T) {
	dir := t.TempDir()
	absSub := filepath.ToSlash(filepath.Join(dir, "sub", "vpc.tf"))
	tflintSARIF := fmt.Sprintf(`{"runs":[{"tool":{"driver":{"rules":[
		{"id":"rule_warn","properties":{"tags":["MEDIUM"]}},
		{"id":"rule_dup","helpUri":"https://tflint.example/dup"}
	]}},"results":[
		{"ruleId":"rule_warn","level":"warning","message":{"text":"warn msg"},"locations":[{"physicalLocation":{"artifactLocation":{"uri":"./sub\\vpc.tf"},"region":{"startLine":4}}}]},
		{"ruleId":"rule_dup","level":"warning","message":{"text":"first medium"},"locations":[{"physicalLocation":{"artifactLocation":{"uri":"main.tf"},"region":{"startLine":10}}}]}
	]}]}`, )
	trivySARIF := fmt.Sprintf(`{"runs":[{"tool":{"driver":{"rules":[
		{"id":"rule_dup","properties":{"security-severity":"8.2"}},
		{"id":"rule_crit","properties":{"tags":["CRITICAL"]}},
		{"id":"rule_low","properties":{"security-severity":2.5}}
	]}},"results":[
		{"ruleId":"rule_dup","level":"error","message":{"text":"higher dup"},"locations":[{"physicalLocation":{"artifactLocation":{"uri":"main.tf"},"region":{"startLine":10}}}]},
		{"ruleId":"rule_crit","level":"note","message":{"text":"crit msg"},"locations":[{"physicalLocation":{"artifactLocation":{"uri":"file:///%s"},"region":{"startLine":1}}}]},
		{"ruleId":"rule_low","level":"none","message":{"text":"low msg"},"locations":[{"physicalLocation":{"artifactLocation":{"uri":"main.tf"},"region":{"startLine":20}}}]}
	]}]}`, strings.TrimPrefix(absSub, "/"))

	got, err := normalizer.Normalize(dir, []scanner.RawOutput{
		{Tool: "tflint", SarifJSON: []byte(tflintSARIF)},
		{Tool: "trivy", SarifJSON: []byte(trivySARIF)},
	})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if len(got) != 4 {
		t.Fatalf("got %d findings, want 4 after dedup", len(got))
	}
	if got[0].RuleId != "rule_crit" || got[0].Severity != normalizer.SeverityCritical || got[0].FilePath != "sub/vpc.tf" {
		t.Fatalf("unexpected top finding: %+v", got[0])
	}
	if got[1].RuleId != "rule_dup" || got[1].Severity != normalizer.SeverityHigh || got[1].SourceTool != "trivy" {
		t.Fatalf("expected higher-severity trivy finding to win dedup: %+v", got[1])
	}
	if got[2].RuleId != "rule_warn" || got[2].Severity != normalizer.SeverityMedium || got[2].FilePath != "sub/vpc.tf" {
		t.Fatalf("unexpected medium finding: %+v", got[2])
	}
	if got[3].RuleId != "rule_low" || got[3].Severity != normalizer.SeverityLow {
		t.Fatalf("unexpected low finding: %+v", got[3])
	}
}

func TestR006_SourceSnippets(t *testing.T) {
	dir := t.TempDir()
	var lines []string
	for i := 1; i <= 40; i++ {
		lines = append(lines, fmt.Sprintf("line_%d", i))
	}
	if err := os.WriteFile(filepath.Join(dir, "main.tf"), []byte(strings.Join(lines, "\n")), 0o600); err != nil {
		t.Fatal(err)
	}

	sarif := `{"runs":[{"results":[
		{"ruleId":"r1","level":"warning","message":{"text":"single"},"locations":[{"physicalLocation":{"artifactLocation":{"uri":"main.tf"},"region":{"startLine":10}}}]},
		{"ruleId":"r2","level":"error","message":{"text":"wide"},"locations":[{"physicalLocation":{"artifactLocation":{"uri":"main.tf"},"region":{"startLine":5,"endLine":35}}}]},
		{"ruleId":"r3","level":"note","message":{"text":"missing"},"locations":[{"physicalLocation":{"artifactLocation":{"uri":"absent.tf"},"region":{"startLine":3}}}]}
	]}]}`

	got, err := normalizer.Normalize(dir, []scanner.RawOutput{{Tool: "tflint", SarifJSON: []byte(sarif)}})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	byRule := map[string]normalizer.NormalizedFinding{}
	for _, f := range got {
		byRule[f.RuleId] = f
	}
	if snip := strings.Split(byRule["r1"].CodeSnippet, "\n"); len(snip) != 7 || snip[0] != "7: line_7" || snip[6] != "13: line_13" {
		t.Fatalf("unexpected r1 snippet: %v", snip)
	}
	if snip := strings.Split(byRule["r2"].CodeSnippet, "\n"); len(snip) != 25 || snip[0] != "2: line_2" || snip[24] != "26: line_26" {
		t.Fatalf("unexpected r2 snippet (len %d): %v", len(snip), snip)
	}
	if byRule["r3"].CodeSnippet != "" {
		t.Fatalf("expected empty snippet for unreadable file, got %q", byRule["r3"].CodeSnippet)
	}
}
