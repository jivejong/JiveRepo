package prompts

import (
	"embed"
	"encoding/xml"
	"fmt"
	"strings"

	"worstplanever/internal/normalizer"
)

//go:generate go run ./sync

//go:embed assets/persona-core.md assets/terraform-auditor.xml
var assetsFS embed.FS

const (
	personaIncludeMarker = "<!-- Include prompts/methodologies/persona-core.md here -->"
	safetyGuardrailTag   = "<safety_guardrail>"
)

type auditRequestXML struct {
	XMLName              xml.Name           `xml:"audit_request"`
	Mode                 string             `xml:"mode,attr"`
	OmittedFindingsCount int                `xml:"omitted_findings_count,attr"`
	ModeInstruction      string             `xml:"mode_instruction"`
	Findings             []promptFindingXML `xml:"findings>finding"`
}

type promptFindingXML struct {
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

func BuildSystemPrompt() (string, error) {
	personaBytes, err := assetsFS.ReadFile("assets/persona-core.md")
	if err != nil {
		return "", fmt.Errorf("reading embedded persona-core.md: %w", err)
	}
	templateBytes, err := assetsFS.ReadFile("assets/terraform-auditor.xml")
	if err != nil {
		return "", fmt.Errorf("reading embedded terraform-auditor.xml: %w", err)
	}

	persona := strings.TrimSpace(string(personaBytes))
	if !strings.Contains(persona, safetyGuardrailTag) {
		return "", fmt.Errorf("persona-core.md missing %s", safetyGuardrailTag)
	}
	template := string(templateBytes)
	if !strings.Contains(template, personaIncludeMarker) {
		return "", fmt.Errorf("terraform-auditor.xml missing include marker %q", personaIncludeMarker)
	}
	return strings.Replace(template, personaIncludeMarker, persona, 1), nil
}

func BuildUserPrompt(mode string, findings []normalizer.NormalizedFinding, omittedCount int) (string, error) {
	instruction, err := modeInstruction(mode)
	if err != nil {
		return "", err
	}
	req := auditRequestXML{
		Mode:                 mode,
		OmittedFindingsCount: omittedCount,
		ModeInstruction:      instruction,
		Findings:             make([]promptFindingXML, 0, len(findings)),
	}
	for _, f := range findings {
		req.Findings = append(req.Findings, promptFindingXML{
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
	data, err := xml.MarshalIndent(req, "", "  ")
	if err != nil {
		return "", err
	}
	return string(data), nil
}

func modeInstruction(mode string) (string, error) {
	switch mode {
	case "dev":
		return "Use mode=\"dev\": full Comic Book Guy developer snark persona.", nil
	case "ci":
		return "Use mode=\"ci\": emit a concise pull-request brief instead of full developer snark.", nil
	default:
		return "", fmt.Errorf("unsupported mode %q", mode)
	}
}
