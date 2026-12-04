package render_test

import (
	"bytes"
	"encoding/xml"
	"strings"
	"testing"

	"worstplanever/internal/ai"
	"worstplanever/internal/normalizer"
	"worstplanever/internal/render"
)

func TestR007_R013_RenderDryRun(t *testing.T) {
	findings := []normalizer.NormalizedFinding{
		{
			SourceTool:  "trivy",
			RuleId:      "AVD-AWS-0086",
			Severity:    normalizer.SeverityHigh,
			FilePath:    "main.tf",
			StartLine:   2,
			EndLine:     4,
			Message:     "Public access block disabled",
			HelpUri:     "https://example.com/avd-aws-0086",
			CodeSnippet: "2: resource \"aws_s3_bucket\" \"b\" {",
		},
	}

	cases := []struct {
		name   string
		format string
		checks []string
	}{
		{"console", "console", []string{"High", "trivy", "AVD-AWS-0086", "main.tf:2-4", "Public access block disabled", "https://example.com/avd-aws-0086"}},
		{"markdown", "markdown", []string{"| High | trivy | `AVD-AWS-0086` | `main.tf:2-4` |", "```hcl", "resource \"aws_s3_bucket\""}},
		{"xml", "xml", []string{"<normalized_findings>", `rule_id="AVD-AWS-0086"`, `severity="High"`}},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			var out bytes.Buffer
			if err := render.RenderDryRun(&out, tc.format, findings); err != nil {
				t.Fatalf("unexpected error: %v", err)
			}
			got := out.String()
			for _, want := range tc.checks {
				if !strings.Contains(got, want) {
					t.Fatalf("output %q missing %q", got, want)
				}
			}
			if tc.format == "xml" {
				var parsed struct {
					XMLName  xml.Name `xml:"normalized_findings"`
					Findings []struct {
						RuleID string `xml:"rule_id,attr"`
					} `xml:"finding"`
				}
				if err := xml.Unmarshal(out.Bytes(), &parsed); err != nil {
					t.Fatalf("invalid xml: %v\n%s", err, got)
				}
				if len(parsed.Findings) != 1 || parsed.Findings[0].RuleID != "AVD-AWS-0086" {
					t.Fatalf("unexpected parsed xml: %+v", parsed)
				}
			}
		})
	}
}

func TestR009_R013_RenderZeroFindings(t *testing.T) {
	cases := []struct {
		name   string
		format string
		dryRun bool
		want   string
	}{
		{"console", "console", false, "PASS"},
		{"markdown", "markdown", false, "**Verdict:** PASS"},
		{"xml live", "xml", false, "<terraform_audit>"},
		{"xml dry-run", "xml", true, "<normalized_findings>"},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			var out bytes.Buffer
			if err := render.RenderZeroFindings(&out, tc.format, tc.dryRun); err != nil {
				t.Fatalf("unexpected error: %v", err)
			}
			got := out.String()
			if !strings.Contains(got, tc.want) {
				t.Fatalf("output %q missing %q", got, tc.want)
			}
			if tc.format == "xml" && !tc.dryRun {
				var audit struct {
					XMLName xml.Name `xml:"terraform_audit"`
					Verdict struct {
						Pass bool `xml:"pass,attr"`
					} `xml:"verdict"`
				}
				if err := xml.Unmarshal(out.Bytes(), &audit); err != nil || !audit.Verdict.Pass {
					t.Fatalf("expected valid passing DC-02 xml, got err=%v pass=%v\n%s", err, audit.Verdict.Pass, got)
				}
			}
		})
	}
}

func TestR008_R013_RenderAuditReport(t *testing.T) {
	report := ai.AuditReport{
		OpeningRoast: "Worst. Plan. Ever.",
		Findings: []ai.AuditFinding{
			{
				RuleID:         "AVD-AWS-0086",
				File:           "main.tf",
				Line:           3,
				CBGRoast:       "Public S3 bucket detected.",
				RecommendedFix: `resource "aws_s3_bucket_public_access_block" "b" {}`,
			},
		},
		Verdict: ai.Verdict{Pass: false, Text: "FAIL: Block public access."},
	}

	cases := []struct {
		name   string
		format string
		checks []string
	}{
		{"console", "console", []string{"Worst. Plan. Ever.", "AVD-AWS-0086", "main.tf:3", "Recommended fix:", "Verdict: FAIL"}},
		{"markdown", "markdown", []string{"## WorstPlanEver Terraform Audit", "### AVD-AWS-0086 (`main.tf:3`)", "```hcl", "**Verdict (FAIL):**"}},
		{"xml", "xml", []string{"<terraform_audit>", `<finding rule_id="AVD-AWS-0086" file="main.tf" line="3">`, `<verdict pass="false">`}},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			var out bytes.Buffer
			if err := render.RenderAuditReport(&out, tc.format, report); err != nil {
				t.Fatalf("unexpected error: %v", err)
			}
			got := out.String()
			for _, want := range tc.checks {
				if !strings.Contains(got, want) {
					t.Fatalf("output %q missing %q", got, want)
				}
			}
			if tc.format == "xml" {
				parsed, err := ai.ParseAuditXML(got)
				if err != nil || parsed.Verdict.Pass || len(parsed.Findings) != 1 {
					t.Fatalf("expected valid DC-02 xml round-trip, got err=%v parsed=%+v\n%s", err, parsed, got)
				}
			}
		})
	}
}
