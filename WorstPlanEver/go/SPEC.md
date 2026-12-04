<requirements_spec source="user_chat" version="0.2" project="WorstPlanEver">
<goal>
<idea>A command-line Terraform analyzer that orchestrates local static analysis scanners, normalizes their findings with source context, and renders an infrastructure audit report in the Jeff Albertson (Comic Book Guy) persona.</idea>
<problem>Engineers and platform teams ignore noisy Terraform linter output and security warnings, while ad-hoc shell scripts become brittle when merging multi-scanner outputs and generating actionable pull request feedback.</problem>
<success>Running the CLI against a directory of misconfigured Terraform files executes the configured scanners, merges findings with source line snippets, renders a Jeff Albertson audit report with remediation snippets, and returns the expected severity-gated exit code.</success>
<actors>
<actor>Developer running local Terraform checks from a terminal</actor>
<actor>CI runner executing automated pull request checks</actor>
<actor>Local static analysis scanner binaries</actor>
<actor>External LLM service</actor>
</actors>
</goal>
<tier visibility="public">T1; tier rules apply by reference. <deviation>none</deviation></tier>
<requirements>
<requirement id="R-001" priority="must" source="user" status="active">

<title>Reject missing target path</title>
<statement>The analyzer MUST reject an invocation when the target directory path does not exist on disk.</statement>
<verification>
<criterion>Given a target path that does not exist, when the user runs the analyzer, then the process writes an error message naming the invalid path to stderr and exits with a non-zero status code.</criterion>
</verification>
</requirement>
<requirement id="R-002" priority="must" source="user" status="active">
<title>Execute configured Terraform scanners</title>
<statement>The analyzer MUST execute all configured Terraform static analysis scanners against the target directory.</statement>
<verification>
<criterion>Given a directory containing Terraform files with known lint and security issues, when the user runs the analyzer, then findings from every installed configured scanner appear in the normalized output.</criterion>
<criterion>Given an existing directory containing zero Terraform files, when the user runs the analyzer, then the analyzer reports zero findings and exits with code 0.</criterion>
</verification>
</requirement>
<requirement id="R-003" priority="must" source="user" status="active">
<title>Degrade when one scanner is absent</title>
<statement>The analyzer MUST continue analysis with remaining scanners when one configured scanner binary is absent from the system path.</statement>
<verification>
<criterion>Given only one of the configured scanners is installed on the system path, when the user runs the analyzer, then the process writes a warning naming the missing scanner to stderr and completes analysis using the available scanner.</criterion>
<criterion>Given zero configured scanner binaries are installed on the system path, when the user runs the analyzer, then the process writes an error to stderr and exits with code 2.</criterion>
</verification>
</requirement>
<requirement id="R-004" priority="must" source="user" status="active">
<title>Report fatal scanner failures</title>
<statement>The analyzer MUST abort with an error when a scanner terminates with a fatal exit code.</statement>
<verification>
<criterion>Given a scanner exits with an unexpected non-zero failure code rather than its findings-detected code, when the user runs the analyzer, then the process writes the scanner error output to stderr and exits with a non-zero status code.</criterion>
</verification>
</requirement>
<requirement id="R-005" priority="must" source="user" status="active">
<title>Deduplicate overlapping findings</title>
<statement>The analyzer MUST merge duplicate findings sharing the same rule identifier at the same file location.</statement>
<verification>
<criterion>Given scanner outputs containing two findings with identical file path, starting line number, and rule identifier, when normalization runs, then only one finding appears in the normalized list.</criterion>
</verification>
</requirement>
<requirement id="R-006" priority="must" source="user" status="active">
<title>Attach Terraform source snippets</title>
<statement>The analyzer MUST attach surrounding Terraform source lines for each normalized finding.</statement>
<verification>
<criterion>Given a finding at line 10 of a 30-line Terraform file, when normalization runs, then the finding includes lines 7 through 13 with line numbers.</criterion>
<criterion>Given a finding whose extracted context exceeds 25 lines, when normalization runs, then the snippet is truncated to 25 lines.</criterion>
</verification>
</requirement>
<requirement id="R-007" priority="must" source="user" status="active">
<title>Dry-run without external AI calls</title>
<statement>The analyzer MUST output normalized findings without contacting an external AI service when dry-run mode is enabled.</statement>
<verification>
<criterion>Given dry-run mode is enabled and no AI API key is set, when the user runs analysis against misconfigured Terraform files, then the analyzer outputs the normalized findings and makes zero network requests.</criterion>
</verification>
</requirement>
<requirement id="R-008" priority="must" source="user" status="active">
<title>Generate persona audit report</title>
<statement>The analyzer MUST generate a Jeff Albertson persona audit report from normalized findings when at least one finding exists.</statement>
<verification>
<criterion>Given at least one normalized finding and a configured AI API key, when the user runs analysis without dry-run mode, then the output contains an opening verdict, per-finding commentary, remediation code guidance, and a pass/fail verdict conforming to DC-02.</criterion>
<criterion>Given dry-run mode is disabled and no AI API key is set, when the user runs analysis on files with findings, then the process writes a missing-key error to stderr and exits with a non-zero status code.</criterion>
</verification>
</requirement>
<requirement id="R-009" priority="must" source="user" status="active">
<title>Skip AI call on zero findings</title>
<statement>The analyzer MUST skip the external AI request when scanners report zero findings.</statement>
<verification>
<criterion>Given a Terraform directory that produces zero scanner findings, when the user runs analysis, then the analyzer outputs a zero-findings pass message without contacting the AI service and exits with code 0.</criterion>
</verification>
</requirement>
<requirement id="R-010" priority="must" source="user" status="active">
<title>Enforce artifact-only critique guardrail</title>
<statement>The analyzer MUST constrain AI-generated commentary to infrastructure artifacts rather than personal attributes.</statement>
<verification>
<criterion>Given any non-empty finding set, when the AI system prompt is assembled, then it includes the shared persona guardrail forbidding personal attacks and directing critique exclusively at configuration, policy, or risk defects.</criterion>
</verification>
</requirement>
<requirement id="R-011" priority="must" source="user" status="active">
<title>Gate process exit code by severity</title>
<statement>The analyzer MUST exit with code 1 when any finding meets or exceeds the configured fail-on severity threshold.</statement>
<verification>
<criterion>Given a high-severity finding and fail-on set to high, when analysis completes, then the process exits with code 1.</criterion>
<criterion>Given only low-severity findings and fail-on set to high, when analysis completes, then the process exits with code 0.</criterion>
<criterion>Given fail-on set to none, when analysis completes with critical findings, then the process exits with code 0.</criterion>
<criterion>Given an unrecognized fail-on value, when the user invokes the analyzer, then the process writes a validation error to stderr and exits with a non-zero status code.</criterion>
</verification>
</requirement>
<requirement id="R-012" priority="should" source="user" status="active">
<title>Switch commentary tone by audience mode</title>
<statement>The analyzer SHOULD adjust commentary tone between developer snark mode or concise CI mode based on the selected mode option.</statement>
<verification>
<criterion>Given mode set to ci, when the AI request is constructed, then the prompt instructs the model to emit a concise pull-request brief instead of full developer snark.</criterion>
<criterion>Given an unrecognized mode value, when the user invokes the analyzer, then the process writes a validation error to stderr and exits with a non-zero status code.</criterion>
</verification>
</requirement>
<requirement id="R-013" priority="should" source="user" status="active">
<title>Render multiple output formats</title>
<statement>The analyzer SHOULD render the audit report in terminal format, Markdown format, or raw XML format based on the selected format option.</statement>
<verification>
<criterion>Given format set to markdown, when analysis completes, then stdout contains Markdown suitable for pasting into a pull request comment.</criterion>
<criterion>Given format set to xml, when analysis completes, then stdout contains only well-formed XML matching DC-02.</criterion>
<criterion>Given an unrecognized format value, when the user invokes the analyzer, then the process writes a validation error to stderr and exits with a non-zero status code.</criterion>
</verification>
</requirement>
<requirement id="R-014" priority="should" source="user" status="active">
<title>Cap findings sent to the AI service</title>
<statement>The analyzer SHOULD cap the AI prompt payload at the 25 highest-severity findings.</statement>
<verification>
<criterion>Given 40 normalized findings across severities, when the AI payload is constructed, then only the 25 highest-severity findings are included along with an omitted-findings count of 15.</criterion>
</verification>
</requirement>
</requirements>
<data_contracts>
<contract id="DC-01">NormalizedFinding: SourceTool (tflint | trivy), RuleId (string), Severity (Critical | High | Medium | Low), FilePath (relative string), StartLine (int), EndLine (int), Message (string), HelpUri (optional string), CodeSnippet (string, max 25 lines with line numbers). Transient per run; no persistence.</contract>
<contract id="DC-02">AuditReport XML (&lt;terraform_audit&gt;): root element containing &lt;opening_roast&gt; (string), &lt;findings&gt; with zero or more &lt;finding rule_id="..." file="..." line="..."&gt; elements (each containing &lt;cbg_roast&gt; and &lt;recommended_fix&gt;), and &lt;verdict pass="true|false"&gt; (string). Markdown fences wrapping XML from the AI response are stripped before parsing.</contract>
<contract id="DC-03">CLI Interface: executable `WorstPlanEver` with command `WorstPlanEver analyze &lt;path&gt;` (default `.`) and options `--mode` (`dev` | `ci`, default `dev`), `--format` (`console` | `markdown` | `xml`, default `console`), `--fail-on` (`critical` | `high` | `medium` | `low` | `none`, default `high`), `--dry-run` (bool, default `false`), `--model` (string, default `gemini-3.1-flash-lite`). Environment variable: `GEMINI_API_KEY`. Exit codes: `0` pass, `1` severity threshold breached, `2` missing scanners or fatal invocation error.</contract>
</data_contracts>
<non_goals>
<item>Automatic HCL file modification: the tool recommends fixes in output text and never edits user Terraform files.</item>
<item>GitHub API PR posting: the tool emits Markdown to stdout rather than managing GitHub tokens or posting PR comments directly.</item>
<item>MCP server mode: local IDE protocol integration is out of scope for v0.1.</item>
<item>Multi-run ledger database or RAG storage: findings are transient per CLI invocation.</item>
<item>Automatic installation of tflint or trivy binaries: scanners are expected to be pre-installed on the host PATH.</item>
</non_goals>
<later>
<item priority="could">Native AOT single-binary compilation and container packaging for GitHub Actions.</item>
<item priority="could">MCP server wrapper for direct invocation inside Antigravity or Claude Code.</item>
<item priority="later">Porting the orchestrator to Go as a separate learning exercise.</item>
<item priority="later">Persisting audit XML outputs into the broader Albertson Delivery Suite RAG ledger.</item>
</later>
<constraints>
    <constraint basis="given" area="technical">Language and runtime: Go (latest stable release, compiled to a single static binary).</constraint>
    <constraint basis="given" area="technical">External scanners orchestrated via local subprocesses: `tflint --format=sarif` (exit code 0 clean, exit code 2 findings detected, other codes fatal) and `trivy config --format sarif &lt;dir&gt;` (exit code 0 success, non-zero fatal).</constraint>
    <constraint basis="given" area="technical">AI integration: official Google GenAI Go SDK (`google.golang.org/genai`) behind a small local interface so providers remain swappable.</constraint>
    <constraint basis="given" area="technical">Reuse the shared Albertson Delivery Suite `persona-core.md` voice and safety guardrail alongside a Terraform-specific methodology canon prompt.</constraint>
    <constraint basis="chosen" area="technical">CLI argument parsing with `spf13/cobra` and terminal rendering with `charmbracelet/lipgloss` (or standard library `text/tabwriter` to minimize dependencies).</constraint>
    <constraint basis="chosen" area="technical">Subprocess execution uses `os/exec` with `context.WithTimeout` (60 seconds) and `golang.org/x/sync/errgroup` for parallel scanner execution.</constraint>
    <constraint basis="chosen" area="technical">JSON and XML parsing use Go's standard library `encoding/json` and `encoding/xml`.</constraint>
    <constraint basis="given" area="environment">Runs locally on developer workstations and in headless CI runners where `tflint` and `trivy` are available on PATH.</constraint>
    <constraint basis="given" area="working">Primary build agent: Antigravity, following the clean-code prompt pipeline (Stage 3 Design/Plan -> Stage 4 Build -> Stage 5 Trim).</constraint>
    <constraint basis="given" area="working">Repository naming conventions: idiomatic lowercase Go package and file names (compiled binary named `WorstPlanEver` to match DC-03); kebab-case for Markdown files (excluding pipeline-mandated uppercase files such as SPEC.md, DESIGN.md, PLAN.md, AGENTS.md, and README.md).</constraint>
    <constraint basis="chosen" area="working">Unit tests use Go's standard `testing` package with table-driven tests and mock SARIF JSON fixtures so the test suite runs offline without invoking live scanners or external LLM APIs.</constraint>
    <constraint basis="given" area="technical">Prompt assets (`../prompts/persona-core.md` and `../prompts/terraform-auditor.xml`) are synced into the Go module at build/generate time and compiled into the binary via `embed.FS` (avoiding `..` paths in `//go:embed`) so the executable runs standalone from any working directory.</constraint>
  </constraints>
<assumption status="open">Tier is set to T1 (personal/portfolio CLI tool with boundary validation, clear errors, and Must-requirement tests; no retries or config file system).</assumption>
<assumption status="confirmed">Default AI model ID is `gemini-3.1-flash-lite`.</assumption>
<assumption status="open">Subprocess execution timeout defaults to 60 seconds per run.</assumption>
<assumption status="open">Terraform source context window is +/- 3 lines around the finding span, capped at 25 lines per snippet.</assumption>
<assumption status="open">AI prompt payload is capped at the top 25 findings sorted by descending severity.</assumption>
<assumption status="open">Default `--fail-on` threshold is `high`, default `--mode` is `dev`, and default `--format` is `console`.</assumption>
</assumptions_and_debt>
<open_questions>
<question blocks="design">Should Native AOT compilation be enforced in v0.1 (`PublishAot=true`), or deferred to a later slice?</question>
<question blocks="design">Should the tool ever invoke `tflint --init` automatically, or assume the user has initialized tflint plugins?</question>
<question blocks="nothing">Should `persona-core.md` be embedded as a resource inside the binary or loaded relative to the repository path?</question>
</open_questions>
<change_log>
<entry version="0.1" date="2026-12-02" r_ids="R-001,R-002,R-003,R-004,R-005,R-006,R-007,R-008,R-009,R-010,R-011,R-012,R-013,R-014">Initial specification for WorstPlanEver formatted to requirements_spec v2.1 schema.</entry>
<entry version="0.2" date="2026-12-04" r_ids="R-008">Updated DC-03 default --model from gemini-2.5-flash to gemini-3.1-flash-lite.</entry>
</change_log>
<gate_report stage="requirements_chat" date="2026-12-02">
<check n="1" result="na">No HANDOFF.md packet was provided; requirements were synthesized directly from user-confirmed discussion.</check>
<check n="2" result="pass">All 14 requirements have a source, matching priority/keyword (MUST/SHOULD), and observable verification criteria.</check>
<check n="3" result="pass">Every criterion uses Given/When/Then observable behavior and avoids banned vague words.</check>
<check n="4" result="pass">All requirement statements are solution-neutral; C#, .NET 11, packages, and scanner binaries are isolated in constraints.</check>
<check n="5" result="pass">non_goals contains five explicit exclusions with one-line reasons.</check>
<check n="6" result="na">No prior HANDOFF.md packet items to reconcile.</check>
<check n="7" result="pass">Every constraint specifies basis (given or chosen) and area (technical, environment, or working).</check>
<check n="8" result="pass">No open question blocks a requirement; remaining questions block design only or nothing.</check>
<check n="9" result="pass">All unconfirmed defaults (tier, model, timeout, snippet window, finding cap, CLI defaults) are recorded in assumptions_and_debt with status open.</check>
<summary>Drafted v0.1 SPEC.md for WorstPlanEver at assumed tier T1 with 11 Must and 3 Should requirements covering scanner orchestration, graceful degradation, SARIF deduplication, source snippet extraction, dry-run mode, persona-guarded AI reporting, severity exit gating, audience modes, and output formats. C# (.NET 11), tflint, trivy, package choices, and polyglot repo casing rules are captured strictly under constraints. Deferred auto-fixing, PR API posting, MCP mode, RAG persistence, and Go porting to non_goals and later. Ready for Stage 3 (03-design-planner.md) once open assumptions are confirmed.</summary>
</gate_report>
</requirements_spec>
