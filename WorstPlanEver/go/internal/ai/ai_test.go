package ai_test

import (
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
		wantPass  bool
		wantCount int
	}{
		{"raw valid xml", validBody, false, 1},
		{"xml fenced", "```xml\n" + validBody + "\n```", false, 1},
		{"plain fenced", "```\n" + validBody + "\n```", false, 1},
		{"passing empty findings", `<terraform_audit><opening_roast>Barely acceptable.</opening_roast><findings></findings><verdict pass="true">PASS</verdict></terraform_audit>`, true, 0},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			got, err := ai.ParseAuditXML(tc.raw)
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
