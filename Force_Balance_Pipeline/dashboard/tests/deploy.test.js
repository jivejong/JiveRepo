// Tests of the deploy form's pure rules (doc 06 "Manual deployment path"): validation, the request shape, the reason labels against the
// Python sources, and the agent's decision time. node --test, no browser.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { describe, it } from "node:test";
import { fileURLToPath } from "node:url";

import { KNOWN_CODES, buildRequest, classifyDeployResult, nextAgentDecision, reasonLabel, validate } from "../src/lib/deploy.js";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const good = { disturbanceId: "FIXD4", jedi: ["windu"], starship: "arc_170", rationale: "Because." };

describe("validate", () => {
  it("accepts a good form", () => assert.deepEqual(validate(good), []));
  it("needs 1 to 4 distinct Jedi", () => {
    assert.ok(validate({ ...good, jedi: [] }).length);
    assert.ok(validate({ ...good, jedi: ["a", "b", "c", "d", "e"] }).length);
    assert.ok(validate({ ...good, jedi: ["a", "a"] }).length);
    assert.deepEqual(validate({ ...good, jedi: ["a", "b", "c", "d"] }), []);
  });
  it("needs a starship and a slug-shaped id", () => {
    assert.ok(validate({ ...good, starship: "" }).length);
    assert.ok(validate({ ...good, starship: "Arc 170" }).length);
    assert.ok(validate({ ...good, jedi: ["Windu"] }).length);
  });
  it("needs a valid incident id", () => {
    assert.ok(validate({ ...good, disturbanceId: "" }).length);
    assert.ok(validate({ ...good, disturbanceId: "a b" }).length);
  });
  it("needs a rationale of 1 to 2000 characters after trimming", () => {
    assert.ok(validate({ ...good, rationale: "   " }).length);
    assert.deepEqual(validate({ ...good, rationale: " ".concat("x".repeat(2000), " ") }), []);
    assert.ok(validate({ ...good, rationale: "x".repeat(2001) }).length);
  });
});

describe("buildRequest", () => {
  it("has exactly the four keys, with the rationale trimmed", () => {
    const body = buildRequest({ ...good, rationale: "  Because.  " });
    assert.deepEqual(Object.keys(body).sort(), ["disturbance_id", "jedi_ids", "rationale", "starship_id"]);
    assert.deepEqual(body, { disturbance_id: "FIXD4", jedi_ids: ["windu"], starship_id: "arc_170", rationale: "Because." });
  });
});

describe("reasonLabel", () => {
  const constraints = readFileSync(join(ROOT, "agent", "constraints.py"), "utf-8");
  const deploySrc = readFileSync(join(ROOT, "serving", "deploy.py"), "utf-8");
  const fromReasons = [.../REASONS\s*=\s*\(([^)]*)\)/.exec(constraints)[1].matchAll(/"([a-z0-9_]+)"/g)].map((m) => m[1]);
  const fromDeploy = [
    ...[...deploySrc.matchAll(/\["reasons"\] = \["([a-z0-9_]+)"\]/g)].map((m) => m[1]),
    ...[...deploySrc.matchAll(/reasons=\["([a-z0-9_]+)"\]/g)].map((m) => m[1]),
    ...[...deploySrc.matchAll(/append\("([a-z0-9_]+)"\)/g)].map((m) => m[1]),
    ...[...deploySrc.matchAll(/return None, "([a-z0-9_]+)"/g)].map((m) => m[1]),
  ];
  it("finds the codes in the sources", () => {
    assert.equal(fromReasons.length, 17);
    for (const c of ["quota_hour", "not_open", "unknown_incident", "agent_cycle_in_progress", "already_decided", "internal_error", "write_outcome_unknown", "invalid_request",
      "mark_failed", "refresh_failed", "merge_result_unknown"]) assert.ok(fromDeploy.includes(c), c);
  });
  it("has a label, not the code, for every constraint and service code", () => {
    for (const code of [...fromReasons, ...fromDeploy]) {
      assert.notEqual(reasonLabel(code), code, code);
      assert.ok(KNOWN_CODES.includes(code), code);
    }
  });
  it("labels the Job 1 reasons of agent/jobs.py", () => {
    const jobs = readFileSync(join(ROOT, "agent", "jobs.py"), "utf-8");
    for (const code of [...jobs.matchAll(/"(job1_running|jobs_api_error)"/g)].map((m) => m[1])) assert.notEqual(reasonLabel(code), code);
    assert.notEqual(reasonLabel("jedi_unavailable"), "jedi_unavailable");
  });
  it("shows an unknown code as itself", () => {
    assert.equal(reasonLabel("brand_new_code"), "brand_new_code");
    assert.equal(reasonLabel("constructor"), "constructor");
  });
});

describe("nextAgentDecision", () => {
  const at = (s) => Date.parse(s);
  const early = at("2026-10-20T00:00:00Z");                   // a clock before every first-seen time below: no stepping
  it("is the first even-hour :11 strictly after the first-seen time plus 30 minutes", () => {
    assert.equal(nextAgentDecision("2026-10-21T02:11:00Z", early), "2026-10-21T04:11:00.000Z");     // seen at an even-hour cycle: two hours later
    assert.equal(nextAgentDecision("2026-10-21T01:30:00Z", early), "2026-10-21T02:11:00.000Z");
    assert.equal(nextAgentDecision("2026-10-21T02:50:00Z", early), "2026-10-21T04:11:00.000Z");
    assert.equal(nextAgentDecision("2026-10-21T01:41:00Z", early), "2026-10-21T04:11:00.000Z");     // 02:11 is exactly 30 min later: not strictly after
    assert.equal(nextAgentDecision("2026-10-21T01:40:59Z", early), "2026-10-21T02:11:00.000Z");
    assert.equal(nextAgentDecision("2026-10-21T22:50:00Z", early), "2026-10-22T00:11:00.000Z");
  });
  it("never names an odd hour, so never 03:11 either", () => {
    for (let h = 0; h < 24; h++) for (const m of [0, 11, 29, 30, 31, 59]) {
      const iso = `2026-10-21T${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}:00Z`;
      const slot = new Date(nextAgentDecision(iso, early));
      assert.equal(slot.getUTCHours() % 2, 0, iso);
      assert.equal(slot.getUTCMinutes(), 11, iso);
      assert.ok(slot.getTime() >= Date.parse(iso) + 30 * 60000, iso);
    }
  });
  it("steps forward two hours at a time when that time has passed", () => {
    assert.equal(nextAgentDecision("2026-10-21T02:10:00Z", at("2026-10-21T05:30:00Z")), "2026-10-21T06:11:00.000Z");
    assert.equal(nextAgentDecision("2026-10-21T02:10:00Z", at("2026-10-21T04:11:00Z")), "2026-10-21T06:11:00.000Z");
    assert.equal(nextAgentDecision("2026-10-21T02:10:00Z", at("2026-10-21T02:10:59Z")), "2026-10-21T04:11:00.000Z");
  });
  it("is null when the incident has not been seen or the input is bad", () => {
    assert.equal(nextAgentDecision(null, 0), null);
    assert.equal(nextAgentDecision("nonsense", 0), null);
  });
});

describe("classifyDeployResult (R-081, R-082)", () => {
  it("test_r081_post_write_exception_reports_unknown_outcome_as_service_error", () => {
    const view = classifyDeployResult({
      status: 502,
      body: { ok: false, phase: "post_write", reasons: ["write_outcome_unknown"], detail: "RuntimeError" },
    });
    assert.equal(view.kind, "service_error");
    assert.equal(view.heading, "Service error:");
    assert.match(view.messages[0], /outcome is unknown/i);
    assert.doesNotMatch(view.messages[0], /before writing|nothing was written/i);
  });
  it("test_r081_pre_write_exception_reports_nothing_written_as_service_error", () => {
    const view = classifyDeployResult({
      status: 500,
      body: { ok: false, phase: "pre_write", reasons: ["internal_error"], detail: "RuntimeError" },
    });
    assert.equal(view.kind, "service_error");
    assert.equal(view.heading, "Service error:");
    assert.match(view.messages[0], /before writing anything/i);
  });
  it("test_r082_merge_result_unknown_is_labeled_as_service_error_not_constraint", () => {
    const structured = classifyDeployResult({ status: 502, body: { ok: false, phase: "post_write", reasons: ["merge_result_unknown"] } });
    const legacy = classifyDeployResult({ status: 200, body: { ok: false, reasons: ["merge_result_unknown"] } });
    for (const view of [structured, legacy]) {
      assert.equal(view.kind, "service_error");
      assert.equal(view.heading, "Service error:");
      assert.match(view.messages[0], /outcome is unknown/i);
      assert.doesNotMatch(view.messages[0], /before writing|nothing was written/i);
    }
  });
  it("test_d002_constraint_refusal_and_ok_classifications", () => {
    const constraint = classifyDeployResult({ status: 422, body: { ok: false, phase: "constraint", reasons: ["jedi_unavailable"] } });
    assert.equal(constraint.kind, "constraint");
    assert.equal(constraint.heading, "Rejected by the constraint layer:");
    const refused = classifyDeployResult({ status: 409, body: { ok: false, phase: "refused", reasons: ["already_decided"] } });
    assert.equal(refused.kind, "refused");
    assert.equal(refused.heading, "Refused:");
    const disabled = classifyDeployResult({ status: 503, body: { error: "deploy_disabled", why: "fixture_database" } });
    assert.equal(disabled.kind, "refused");
    assert.equal(disabled.heading, "Refused:");
    for (const item of [
      { status: 503, body: { ok: false, phase: "refused", reasons: ["jobs_api_error"] } },
      { status: 500, body: { error: "internal" } },
      { status: 0, body: { error: "network" } },
    ]) {
      assert.equal(classifyDeployResult(item).kind, "service_error");
    }
    const ok = classifyDeployResult({ status: 200, body: { ok: true, deployment_id: "DEP1", warnings: ["mark_failed"] } });
    assert.equal(ok.kind, "ok");
    assert.equal(ok.heading, "Deployed (DEP1)");
    assert.deepEqual(ok.warnings, ["mark_failed"]);
  });
});
