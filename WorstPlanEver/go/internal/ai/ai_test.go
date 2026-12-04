package ai_test

import (
	"context"
	"testing"

	"worstplanever/internal/ai"
)

func TestR008_ParseAuditXML(t *testing.T) {
	validBody := `<terraform_audit>
  <opening_roast>Worst. Bucket. Ever.</opening_roast>
  <findings>
    <finding rule_id="AVD-AWS-0086" file="main.tf" line="3">
      <cbg_roast>Public bucket on line 3.</cbg_roast>
      <recommended_fix><![CDATA[resource "aws_s3_bucket_public_access_block" "b" {}]]></recommended_fix>
    </finding>
  </findings>
  <verdict pass="false">FAIL: Fix public bucket.</verdict>
</terraform_audit>`

	cases := []struct {
		name      string
		raw       string
		wantErr   bool
		wantPass  bool
		wantCount int
	}{
		{"raw valid xml", validBody, false, false, 1},
		{"xml fenced", "```xml\n" + validBody + "\n```", false, false, 1},
		{"plain fenced", "```\n" + validBody + "\n```", false, false, 1},
		{"passing empty findings", `<terraform_audit><opening_roast>Barely acceptable.</opening_roast><findings></findings><verdict pass="true">PASS</verdict></terraform_audit>`, false, true, 0},
		{"wrong root", `<audit><opening_roast>hi</opening_roast><verdict pass="true">PASS</verdict></audit>`, true, false, 0},
		{"missing opening roast", `<terraform_audit><findings></findings><verdict pass="true">PASS</verdict></terraform_audit>`, true, false, 0},
		{"missing verdict", `<terraform_audit><opening_roast>hi</opening_roast><findings></findings></terraform_audit>`, true, false, 0},
		{"missing pass attr", `<terraform_audit><opening_roast>hi</opening_roast><findings></findings><verdict>PASS</verdict></terraform_audit>`, true, false, 0},
		{"malformed xml", `<terraform_audit><opening_roast>broken`, true, false, 0},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			got, err := ai.ParseAuditXML(tc.raw)
			if tc.wantErr {
				if err == nil {
					t.Fatal("expected error, got nil")
				}
				return
			}
			if err != nil {
				t.Fatalf("unexpected error: %v", err)
			}
			if got.Verdict.Pass != tc.wantPass || len(got.Findings) != tc.wantCount {
				t.Fatalf("got pass=%v findings=%d, want pass=%v findings=%d",
					got.Verdict.Pass, len(got.Findings), tc.wantPass, tc.wantCount)
			}
			if tc.wantCount == 1 && got.Findings[0].RecommendedFix == "" {
				t.Fatal("expected non-empty recommended_fix")
			}
		})
	}
}

func TestR008_NewGeminiAuditorValidation(t *testing.T) {
	if _, err := ai.NewGeminiAuditor(context.Background(), "   "); err == nil {
		t.Fatal("expected error for empty API key")
	}
}
