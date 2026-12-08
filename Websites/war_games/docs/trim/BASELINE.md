# Trim baseline: JOSHUA-83

Date: 2026-12-07
Repo HEAD: 84e76b5f953b26cd55cb12015c7d430c0a4f1eb2
SPEC version: 0.4
Tier: T1
Branch at capture: main

## Measures

| Measure | Baseline |
| --- | --- |
| Tests passed | 32 |
| Tests failed | 0 |
| Tests skipped | 0 |
| Suite runtime (`node --test`) | 411.3 ms (wall: 561 ms) |
| Coverage (`node --test --experimental-test-coverage`, `core/` + `tests/play.js`; `shell/` browser-only) | 97.96% lines, 92.44% branches, 96.30% funcs |
| Source lines (physical, 14 shipped `.html`/`.css`/`.js` files) | 1073 (JS-only: 945; non-blank all-source: 960) |
| Test lines (physical, 14 files in `tests/`) | 370 (non-blank: 327) |
| Test-to-implementation ratio | 34.5% (JS-only: 39.2%; non-blank all-source: 34.1%) |
| Shipped payload bytes | 42,371 bytes (ceiling: 133,120 bytes) |
| File count | 28 code/test files (14 shipped source, 14 test) |
| Dependency count | 0 |
| Deepest call / inheritance chain | 9-frame non-recursive call chain (`submit` → `dispatch` → `step` → `converse` → `gameInProgress` → `playNobody` → `searchAll` → `minimax` → `hasLine`); 0 inheritance (no classes) |
