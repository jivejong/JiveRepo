package render

import (
	"encoding/xml"
	"fmt"
	"io"
	"strings"
	"text/tabwriter"

	"worstplanever/internal/ai"
	"worstplanever/internal/normalizer"
)

type auditReportXML struct {
	XMLName      xml.Name `xml:"terraform_audit"`
	OpeningRoast string   `xml:"opening_roast"`
	Findings     struct {
		Items []ai.AuditFinding `xml:"finding"`
	} `xml:"findings"`
	Verdict struct {
		Pass bool   `xml:"pass,attr"`
		Text string `xml:",chardata"`
	} `xml:"verdict"`
}

type normalizedFindingsXML struct {
	XMLName  xml.Name               `xml:"normalized_findings"`
	Findings []normalizedFindingXML `xml:"finding"`
}

type normalizedFindingXML struct {
	SourceTool  string `xml:"source_tool,attr"`
	RuleID      string `xml:"rule_id,attr"`
	Severity    string `xml:"severity,attr"`
	FilePath    string `xml:"file_path,attr"`
	StartLine   int    `xml:"start_line,attr"`
	EndLine     int    `xml:"end_line,attr"`
	Message     string `xml:"message"`
	HelpURI     string `xml:"help_uri,omitempty"`
	CodeSnippet string `xml:"code_snippet,omitempty"`
}

func RenderZeroFindings(w io.Writer, format string, dryRun bool) error {
	switch format {
	case "console", "":
		_, err := io.WriteString(w, "No Terraform findings detected. PASS.\n")
		return err
	case "markdown":
		_, err := io.WriteString(w, "## WorstPlanEver Terraform Audit\n\n**Verdict:** PASS — No Terraform findings detected.\n")
		return err
	case "xml":
		if dryRun {
			return renderDryRunXML(w, nil)
		}
		return renderAuditXML(w, ai.AuditReport{
			OpeningRoast: "No Terraform findings detected.",
			Verdict: ai.Verdict{
				Pass: true,
				Text: "PASS: Zero findings detected.",
			},
		})
	default:
		return fmt.Errorf("unsupported format %q", format)
	}
}

func RenderDryRun(w io.Writer, format string, findings []normalizer.NormalizedFinding) error {
	switch format {
	case "console", "":
		return renderDryRunConsole(w, findings)
	case "markdown":
		return renderDryRunMarkdown(w, findings)
	case "xml":
		return renderDryRunXML(w, findings)
	default:
		return fmt.Errorf("unsupported format %q", format)
	}
}

func RenderAuditReport(w io.Writer, format string, report ai.AuditReport) error {
	switch format {
	case "console", "":
		return renderAuditConsole(w, report)
	case "markdown":
		return renderAuditMarkdown(w, report)
	case "xml":
		return renderAuditXML(w, report)
	default:
		return fmt.Errorf("unsupported format %q", format)
	}
}

func renderAuditConsole(w io.Writer, report ai.AuditReport) error {
	if _, err := fmt.Fprintf(w, "%s\n", report.OpeningRoast); err != nil {
		return err
	}
	if len(report.Findings) > 0 {
		if err := writeAuditConsoleTable(w, report.Findings); err != nil {
			return err
		}
	}
	for _, f := range report.Findings {
		if _, err := fmt.Fprintf(w, "\n--- %s (%s:%d) ---\n%s\n", f.RuleID, f.File, f.Line, f.CBGRoast); err != nil {
			return err
		}
		if f.RecommendedFix != "" {
			if _, err := fmt.Fprintf(w, "Recommended fix:\n%s\n", f.RecommendedFix); err != nil {
				return err
			}
		}
	}
	_, err := fmt.Fprintf(w, "\nVerdict: %s — %s\n", verdictLabel(report.Verdict.Pass), report.Verdict.Text)
	return err
}

func writeAuditConsoleTable(w io.Writer, findings []ai.AuditFinding) error {
	if _, err := io.WriteString(w, "\n"); err != nil {
		return err
	}
	tw := tabwriter.NewWriter(w, 0, 0, 2, ' ', 0)
	if _, err := fmt.Fprintln(tw, "RULE\tLOCATION\tROAST"); err != nil {
		return err
	}
	for _, f := range findings {
		if _, err := fmt.Fprintf(tw, "%s\t%s:%d\t%s\n", f.RuleID, f.File, f.Line, sanitizeSingleLine(f.CBGRoast)); err != nil {
			return err
		}
	}
	return tw.Flush()
}

func renderAuditMarkdown(w io.Writer, report ai.AuditReport) error {
	if _, err := fmt.Fprintf(w, "## WorstPlanEver Terraform Audit\n\n%s\n", report.OpeningRoast); err != nil {
		return err
	}
	for _, f := range report.Findings {
		if _, err := fmt.Fprintf(w, "\n### %s (`%s:%d`)\n\n%s\n", f.RuleID, f.File, f.Line, f.CBGRoast); err != nil {
			return err
		}
		if f.RecommendedFix != "" {
			if _, err := fmt.Fprintf(w, "\n```hcl\n%s\n```\n", f.RecommendedFix); err != nil {
				return err
			}
		}
	}
	_, err := fmt.Fprintf(w, "\n**Verdict (%s):** %s\n", verdictLabel(report.Verdict.Pass), report.Verdict.Text)
	return err
}

func renderAuditXML(w io.Writer, report ai.AuditReport) error {
	var doc auditReportXML
	doc.OpeningRoast = report.OpeningRoast
	doc.Findings.Items = report.Findings
	doc.Verdict.Pass = report.Verdict.Pass
	doc.Verdict.Text = report.Verdict.Text
	return writeXML(w, doc)
}

func verdictLabel(pass bool) string {
	if pass {
		return "PASS"
	}
	return "FAIL"
}

func renderDryRunConsole(w io.Writer, findings []normalizer.NormalizedFinding) error {
	if _, err := fmt.Fprintf(w, "Normalized Terraform findings (%d):\n\n", len(findings)); err != nil {
		return err
	}
	tw := tabwriter.NewWriter(w, 0, 0, 2, ' ', 0)
	if _, err := fmt.Fprintln(tw, "SEVERITY\tTOOL\tRULE\tLOCATION\tMESSAGE"); err != nil {
		return err
	}
	for _, f := range findings {
		if _, err := fmt.Fprintf(tw, "%s\t%s\t%s\t%s\t%s\n",
			f.Severity, f.SourceTool, f.RuleId, formatLocation(f), sanitizeSingleLine(f.Message)); err != nil {
			return err
		}
	}
	if err := tw.Flush(); err != nil {
		return err
	}
	for _, f := range findings {
		if f.HelpUri == "" && f.CodeSnippet == "" {
			continue
		}
		if _, err := fmt.Fprintf(w, "\n--- [%s] %s (%s) ---\n", f.Severity, f.RuleId, formatLocation(f)); err != nil {
			return err
		}
		if f.HelpUri != "" {
			if _, err := fmt.Fprintf(w, "Help: %s\n", f.HelpUri); err != nil {
				return err
			}
		}
		if f.CodeSnippet != "" {
			if _, err := fmt.Fprintf(w, "%s\n", f.CodeSnippet); err != nil {
				return err
			}
		}
	}
	return nil
}

func renderDryRunMarkdown(w io.Writer, findings []normalizer.NormalizedFinding) error {
	if _, err := fmt.Fprintf(w, "## WorstPlanEver Dry-Run Findings (%d)\n\n", len(findings)); err != nil {
		return err
	}
	if _, err := io.WriteString(w, "| Severity | Tool | Rule | Location | Message |\n| --- | --- | --- | --- | --- |\n"); err != nil {
		return err
	}
	for _, f := range findings {
		if _, err := fmt.Fprintf(w, "| %s | %s | `%s` | `%s` | %s |\n",
			f.Severity, f.SourceTool, escapeMarkdownCell(f.RuleId), formatLocation(f), escapeMarkdownCell(f.Message)); err != nil {
			return err
		}
	}
	for _, f := range findings {
		if f.HelpUri == "" && f.CodeSnippet == "" {
			continue
		}
		if _, err := fmt.Fprintf(w, "\n### [%s] %s (`%s`)\n", f.Severity, f.RuleId, formatLocation(f)); err != nil {
			return err
		}
		if f.HelpUri != "" {
			if _, err := fmt.Fprintf(w, "\nHelp: %s\n", f.HelpUri); err != nil {
				return err
			}
		}
		if f.CodeSnippet != "" {
			if _, err := fmt.Fprintf(w, "\n```hcl\n%s\n```\n", f.CodeSnippet); err != nil {
				return err
			}
		}
	}
	return nil
}

func renderDryRunXML(w io.Writer, findings []normalizer.NormalizedFinding) error {
	doc := normalizedFindingsXML{
		Findings: make([]normalizedFindingXML, 0, len(findings)),
	}
	for _, f := range findings {
		doc.Findings = append(doc.Findings, normalizedFindingXML{
			SourceTool:  f.SourceTool,
			RuleID:      f.RuleId,
			Severity:    string(f.Severity),
			FilePath:    f.FilePath,
			StartLine:   f.StartLine,
			EndLine:     f.EndLine,
			Message:     f.Message,
			HelpURI:     f.HelpUri,
			CodeSnippet: f.CodeSnippet,
		})
	}
	return writeXML(w, doc)
}

func writeXML(w io.Writer, v any) error {
	data, err := xml.MarshalIndent(v, "", "  ")
	if err != nil {
		return err
	}
	_, err = w.Write(append(data, '\n'))
	return err
}

func formatLocation(f normalizer.NormalizedFinding) string {
	if f.StartLine <= 0 {
		return f.FilePath
	}
	if f.EndLine <= f.StartLine {
		return fmt.Sprintf("%s:%d", f.FilePath, f.StartLine)
	}
	return fmt.Sprintf("%s:%d-%d", f.FilePath, f.StartLine, f.EndLine)
}

func sanitizeSingleLine(s string) string {
	s = strings.ReplaceAll(s, "\r\n", " ")
	return strings.ReplaceAll(s, "\n", " ")
}

func escapeMarkdownCell(s string) string {
	return strings.ReplaceAll(sanitizeSingleLine(s), "|", "\\|")
}
