# Trim Baseline: WorstPlanEver (Go)

Date: 2026-12-04
Branch: main
Repo HEAD: f2edcc9b28e601d71832ecc69dde3ff7908aa90b (WorstPlanEver/go unchanged since report HEAD 2b708e1196ee06c69e2d005237b418f916d95106)
Tier: T1 (existing)
SPEC version: 0.2

## Measures

| Measure | Value |
| --- | --- |
| Tests passed | 19 top-level (62 subtests) |
| Tests failed | 0 |
| Tests skipped | 0 |
| Suite runtime (`go test -v -count=1 -cover ./...`) | 6.11s wall-clock (2.371s package sum) |
| Coverage (`internal/ai`) | 60.0% |
| Coverage (`internal/app`) | 80.9% |
| Coverage (`internal/cli`) | 100.0% |
| Coverage (`internal/normalizer`) | 86.4% |
| Coverage (`internal/prompts`) | 81.5% |
| Coverage (`internal/render`) | 72.9% |
| Coverage (`internal/scanner`) | 73.0% |
| Coverage (`cmd/worstplanever`, `internal/prompts/sync`) | 0.0% (no tests) |
| Source lines (11 `.go` files) | 1294 |
| Test lines (7 `*_test.go` files) | 991 |
| Test-to-implementation ratio | 76.6% |
| Go file count | 18 (11 source, 7 test) |
| Dependencies (`go.mod`) | 3 direct (`cobra`, `x/sync`, `genai`), 19 indirect (22 total) |
| Deepest call chain | 9 frames (`main` → `cli.Execute` → `analyze RunE` → `app.Run` → `normalizer.Normalize` → `addRunFindings` → `toFinding` → `mapSeverity` → `parseCVSS`) |
