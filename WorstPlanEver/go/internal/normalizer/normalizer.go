package normalizer

import (
	"bytes"
	"cmp"
	"encoding/json"
	"fmt"
	"path/filepath"
	"slices"
	"strconv"
	"strings"

	"worstplanever/internal/scanner"
)

type Severity string

const (
	SeverityCritical Severity = "Critical"
	SeverityHigh     Severity = "High"
	SeverityMedium   Severity = "Medium"
	SeverityLow      Severity = "Low"

	maxAIFindings = 25
)

type NormalizedFinding struct {
	SourceTool  string
	RuleId      string
	Severity    Severity
	FilePath    string
	StartLine   int
	EndLine     int
	Message     string
	HelpUri     string
	CodeSnippet string
}

type sarifLog struct {
	Runs []sarifRun `json:"runs"`
}

type sarifRun struct {
	Tool struct {
		Driver struct {
			Rules []sarifRule `json:"rules"`
		} `json:"driver"`
	} `json:"tool"`
	Results []sarifResult `json:"results"`
}

type sarifRule struct {
	ID         string          `json:"id"`
	HelpURI    string          `json:"helpUri"`
	Properties sarifProperties `json:"properties"`
}

type sarifProperties struct {
	Tags             []string        `json:"tags"`
	SecuritySeverity json.RawMessage `json:"security-severity"`
}

type sarifResult struct {
	RuleID  string `json:"ruleId"`
	Level   string `json:"level"`
	Message struct {
		Text string `json:"text"`
	} `json:"message"`
	Locations []struct {
		PhysicalLocation struct {
			ArtifactLocation struct {
				URI string `json:"uri"`
			} `json:"artifactLocation"`
			Region struct {
				StartLine int `json:"startLine"`
				EndLine   int `json:"endLine"`
			} `json:"region"`
		} `json:"physicalLocation"`
	} `json:"locations"`
}

type dedupKey struct {
	filePath  string
	startLine int
	ruleID    string
}

func Normalize(targetDir string, outputs []scanner.RawOutput) ([]NormalizedFinding, error) {
	absTargetDir, _ := filepath.Abs(targetDir)
	var findings []NormalizedFinding
	seen := make(map[dedupKey]int)

	for _, out := range outputs {
		if len(bytes.TrimSpace(out.SarifJSON)) == 0 {
			continue
		}
		var log sarifLog
		if err := json.Unmarshal(out.SarifJSON, &log); err != nil {
			return nil, fmt.Errorf("parsing %s SARIF: %w", out.Tool, err)
		}
		addRunFindings(out.Tool, absTargetDir, log.Runs, &findings, seen)
	}

	attachSnippets(targetDir, findings)
	sortFindings(findings)
	return findings, nil
}

func CapForAI(findings []NormalizedFinding) ([]NormalizedFinding, int) {
	if len(findings) <= maxAIFindings {
		return findings, 0
	}
	return findings[:maxAIFindings], len(findings) - maxAIFindings
}

func ExceedsThreshold(findings []NormalizedFinding, failOn string) bool {
	var threshold int
	switch strings.ToLower(failOn) {
	case "critical":
		threshold = 4
	case "high":
		threshold = 3
	case "medium":
		threshold = 2
	case "low":
		threshold = 1
	default:
		return false
	}
	for _, f := range findings {
		if severityRank(f.Severity) >= threshold {
			return true
		}
	}
	return false
}

func addRunFindings(tool, absTargetDir string, runs []sarifRun, findings *[]NormalizedFinding, seen map[dedupKey]int) {
	for _, run := range runs {
		rules := indexRules(run.Tool.Driver.Rules)
		for _, res := range run.Results {
			finding := toFinding(tool, absTargetDir, res, rules[res.RuleID])
			key := dedupKey{finding.FilePath, finding.StartLine, finding.RuleId}
			idx, ok := seen[key]
			if !ok {
				seen[key] = len(*findings)
				*findings = append(*findings, finding)
				continue
			}
			if severityRank(finding.Severity) > severityRank((*findings)[idx].Severity) {
				(*findings)[idx] = finding
			}
		}
	}
}

func indexRules(rules []sarifRule) map[string]sarifRule {
	byID := make(map[string]sarifRule, len(rules))
	for _, r := range rules {
		byID[r.ID] = r
	}
	return byID
}

func toFinding(tool, absTargetDir string, res sarifResult, rule sarifRule) NormalizedFinding {
	var rawURI string
	var startLine, endLine int
	if len(res.Locations) > 0 {
		loc := res.Locations[0].PhysicalLocation
		rawURI = loc.ArtifactLocation.URI
		startLine = loc.Region.StartLine
		endLine = loc.Region.EndLine
	}
	if endLine < startLine {
		endLine = startLine
	}
	return NormalizedFinding{
		SourceTool: tool,
		RuleId:     res.RuleID,
		Severity:   mapSeverity(rule.Properties, res.Level),
		FilePath:   normalizePath(absTargetDir, rawURI),
		StartLine:  startLine,
		EndLine:    endLine,
		Message:    strings.TrimSpace(res.Message.Text),
		HelpUri:    rule.HelpURI,
	}
}

func mapSeverity(props sarifProperties, level string) Severity {
	for _, tag := range props.Tags {
		switch strings.ToUpper(strings.TrimSpace(tag)) {
		case "CRITICAL":
			return SeverityCritical
		case "HIGH":
			return SeverityHigh
		case "MEDIUM":
			return SeverityMedium
		case "LOW":
			return SeverityLow
		}
	}
	if score, ok := parseCVSS(props.SecuritySeverity); ok {
		return severityFromCVSS(score)
	}
	switch strings.ToLower(strings.TrimSpace(level)) {
	case "error":
		return SeverityHigh
	case "warning":
		return SeverityMedium
	default:
		return SeverityLow
	}
}

func parseCVSS(raw json.RawMessage) (float64, bool) {
	s := strings.TrimSpace(string(raw))
	if s == "" || s == "null" {
		return 0, false
	}
	if strings.HasPrefix(s, `"`) {
		unquoted, err := strconv.Unquote(s)
		if err != nil {
			return 0, false
		}
		s = unquoted
	}
	score, err := strconv.ParseFloat(strings.TrimSpace(s), 64)
	return score, err == nil
}

func severityFromCVSS(score float64) Severity {
	switch {
	case score >= 9.0:
		return SeverityCritical
	case score >= 7.0:
		return SeverityHigh
	case score >= 4.0:
		return SeverityMedium
	default:
		return SeverityLow
	}
}

func normalizePath(absTargetDir, rawURI string) string {
	if rawURI == "" {
		return ""
	}
	p := strings.TrimPrefix(rawURI, "file://")
	if len(p) >= 3 && p[0] == '/' && p[2] == ':' {
		p = p[1:]
	}
	native := filepath.FromSlash(strings.ReplaceAll(p, `\`, "/"))
	if filepath.IsAbs(native) && absTargetDir != "" {
		if rel, err := filepath.Rel(absTargetDir, native); err == nil {
			native = rel
		}
	}
	return filepath.ToSlash(filepath.Clean(native))
}

func sortFindings(findings []NormalizedFinding) {
	slices.SortFunc(findings, func(a, b NormalizedFinding) int {
		if c := cmp.Compare(severityRank(b.Severity), severityRank(a.Severity)); c != 0 {
			return c
		}
		if c := cmp.Compare(a.FilePath, b.FilePath); c != 0 {
			return c
		}
		if c := cmp.Compare(a.StartLine, b.StartLine); c != 0 {
			return c
		}
		return cmp.Compare(a.RuleId, b.RuleId)
	})
}

func severityRank(s Severity) int {
	switch s {
	case SeverityCritical:
		return 4
	case SeverityHigh:
		return 3
	case SeverityMedium:
		return 2
	case SeverityLow:
		return 1
	default:
		return 0
	}
}
