package ai

import (
	"bytes"
	"encoding/xml"
	"errors"
	"fmt"
	"io"
	"strings"
)

type AuditReport struct {
	OpeningRoast string
	Findings     []AuditFinding
	Verdict      Verdict
}

type AuditFinding struct {
	RuleID         string `xml:"rule_id,attr"`
	File           string `xml:"file,attr"`
	Line           int    `xml:"line,attr"`
	CBGRoast       string `xml:"cbg_roast"`
	RecommendedFix string `xml:"recommended_fix"`
}

type Verdict struct {
	Pass bool
	Text string
}

type rawAuditReport struct {
	XMLName      xml.Name       `xml:"terraform_audit"`
	OpeningRoast string         `xml:"opening_roast"`
	Findings     []AuditFinding `xml:"findings>finding"`
	Verdict      *rawVerdict    `xml:"verdict"`
}

type rawVerdict struct {
	Pass *bool  `xml:"pass,attr"`
	Text string `xml:",chardata"`
}

func ParseAuditXML(raw string) (AuditReport, error) {
	cleaned := stripCodeFences(raw)
	if cleaned == "" {
		return AuditReport{}, errors.New("audit XML response is empty")
	}

	dec := xml.NewDecoder(strings.NewReader(cleaned))
	var doc rawAuditReport
	if err := dec.Decode(&doc); err != nil {
		return AuditReport{}, fmt.Errorf("parsing audit XML: %w", err)
	}
	if err := checkNoTrailingXML(dec); err != nil {
		return AuditReport{}, err
	}

	opening := strings.TrimSpace(doc.OpeningRoast)
	if opening == "" {
		return AuditReport{}, errors.New("audit XML missing <opening_roast>")
	}
	if doc.Verdict == nil || doc.Verdict.Pass == nil {
		return AuditReport{}, errors.New("audit XML missing <verdict pass=\"...\">")
	}

	for i := range doc.Findings {
		doc.Findings[i].CBGRoast = strings.TrimSpace(doc.Findings[i].CBGRoast)
		doc.Findings[i].RecommendedFix = strings.TrimSpace(doc.Findings[i].RecommendedFix)
	}
	return AuditReport{
		OpeningRoast: opening,
		Findings:     doc.Findings,
		Verdict: Verdict{
			Pass: *doc.Verdict.Pass,
			Text: strings.TrimSpace(doc.Verdict.Text),
		},
	}, nil
}

func stripCodeFences(raw string) string {
	s := strings.TrimSpace(raw)
	if !strings.HasPrefix(s, "```") {
		return s
	}
	if idx := strings.IndexByte(s, '\n'); idx >= 0 {
		s = s[idx+1:]
	} else {
		return ""
	}
	s = strings.TrimSpace(s)
	s = strings.TrimSuffix(s, "```")
	return strings.TrimSpace(s)
}

func checkNoTrailingXML(dec *xml.Decoder) error {
	for {
		tok, err := dec.Token()
		if err == io.EOF {
			return nil
		}
		if err != nil {
			return fmt.Errorf("parsing trailing audit XML: %w", err)
		}
		if cd, ok := tok.(xml.CharData); !ok || len(bytes.TrimSpace(cd)) > 0 {
			return fmt.Errorf("unexpected trailing XML content after </terraform_audit>")
		}
	}
}
