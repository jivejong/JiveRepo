"""The 12 black-box test groups every faction service must pass."""

import hashlib
import json
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

from gemini_stub import COMPLETION_TOKENS, PORT as STUB_PORT, PROMPT_TOKENS, GeminiStub
from probes import Reply, expect, query_postgres, run_compose, send

FERENGI_LOG = {
    "sector": "Ferenginar",
    "latinum_net": "1250.50",
    "contract_state": "NEGOTIATING",
    "cargo_manifest": {"commodity": "tube grubs", "quantity": 40},
    "summary": "Opening bid on a grub shipment.",
}
FERENGI_ESCALATION = {
    "latinum_net": 9800.25,
    "contract_state": "DISPUTED",
    "cargo_manifest": {"commodity": "latinum bars", "quantity": 3},
    "summary": "The buyer disputes the weight of every bar.",
}
FEDERATION_LOG = {
    "sector": "Sector 001",
    "directive_code": "PRIME-1",
    "alert_condition": "GREEN",
    "hail_payload": {"vessel": "USS Enterprise", "message": "Requesting standard orbit."},
    "logged_at": "2369-04-12T08:30:00Z",
}
FEDERATION_ESCALATION = {
    "directive_code": "OMEGA-4",
    "alert_condition": "RED",
    "hail_payload": {"vessel": "USS Defiant", "message": "Shields up, all hands to stations."},
}
CARDASSIAN_LOG = {
    "sector": "Cardassia Prime",
    "clearance_level": 7,
    "operative_badge": "OB-4471",
    "audit_hash": "9f" * 32,
    "interrogation_notes": "The subject denies any contact with the Bajoran cell.",
}
CARDASSIAN_ESCALATION = {"clearance_level": 9, "interrogation_notes": "The subject names two accomplices."}
# The service, not Gemini, computes the hash of synthesized notes.
CARDASSIAN_ESCALATED = {
    **CARDASSIAN_ESCALATION,
    "audit_hash": hashlib.sha256(CARDASSIAN_ESCALATION["interrogation_notes"].encode()).hexdigest(),
}
CARDASSIAN_SYNTHESIZED = {"sector": "Gamma Quadrant", "operative_badge": "OB-0001"}
KLINGON_LOG = {
    "sector": "Qo'noS",
    "threat_rating": 7,
    "house_name": "House of Martok",
    "honor_status": "GLORIOUS",
    "battle_epoch": 12622780800,
}
KLINGON_ESCALATION = {"threat_rating": 10, "honor_status": "CONTESTED", "battle_epoch": 12622867200}
KLINGON_SYNTHESIZED = {"sector": "Gamma Quadrant", "house_name": "House of Duras", **KLINGON_ESCALATION}
ROMULAN_LOG = {
    "sector": "Romulus",
    "cloak_state": "ENGAGED",
    "subspace_drift": "0.2500",
    "telemetry": {"sensor": "tachyon grid", "reading": 4.5},
}
ROMULAN_ESCALATION = {
    "cloak_state": "FLUCTUATING",
    "subspace_drift": -12.5,
    "telemetry": {"sensor": "gravitic array", "reading": 98.25},
}
# The drift is sent as a number and returned as a string with four decimals.
ROMULAN_ESCALATED = {**ROMULAN_ESCALATION, "subspace_drift": "-12.5000"}
VULCAN_LOG = {
    "sector": "Vulcan",
    "logic_state": "OPTIMAL",
    "sensor_variance": 0.1234567890123456,
    "observation_notes": "The readings follow the predicted curve.",
    "observed_at": "2371-02-03T04:05:06Z",
}
VULCAN_ESCALATION = {
    "logic_state": "PARADOXICAL",
    "sensor_variance": -17.125,
    "observation_notes": "The array reports an effect before its cause.",
}
VULCAN_SYNTHESIZED = {"sector": "Gamma Quadrant", "observed_at": "2372-05-06T07:08:09Z", **VULCAN_ESCALATION}
PROFILES = {
    "vulcan": {
        "faction": "VULCAN",
        "runtime": "rust/axum",
        "table": "bronze.vulcan_logs",
        "valid_log": VULCAN_LOG,
        "invalid_logs": {
            "missing sector": {key: value for key, value in VULCAN_LOG.items() if key != "sector"},
            "empty notes": {**VULCAN_LOG, "observation_notes": ""},
            "NUL in sector": {**VULCAN_LOG, "sector": "Vul" + chr(0) + "can"},
            "unknown logic state": {**VULCAN_LOG, "logic_state": "CURIOUS"},
            "variance that is not a number": {**VULCAN_LOG, "sensor_variance": "high"},
            "infinite variance": {**VULCAN_LOG, "sensor_variance": "Infinity"},
            "variance too large for a double": {**VULCAN_LOG, "sensor_variance": 10**400},
            "missing observed_at": {key: value for key, value in VULCAN_LOG.items() if key != "observed_at"},
            "observed_at without an offset": {**VULCAN_LOG, "observed_at": "2371-02-03T04:05:06"},
            "offset without a colon": {**VULCAN_LOG, "observed_at": "2371-02-03T04:05:06+0530"},
            "a space instead of T": {**VULCAN_LOG, "observed_at": "2371-02-03 04:05:06Z"},
            "observed_at after year 9999 in UTC": {**VULCAN_LOG, "observed_at": "9999-12-31T23:00:00-05:00"},
            "supplied id": {**VULCAN_LOG, "id": "5f0c1c1e-8f6a-4a57-9c55-0d4f4f7a2b11"},
        },
        "changes": {"logic_state": "ANOMALOUS", "sensor_variance": 1.5},
        "invalid_changes": {
            "no mutable field": {},
            "null logic state": {"logic_state": None},
            "immutable sector": {"sector": "Bajor"},
            "immutable observed_at": {"observed_at": "2372-01-01T00:00:00Z"},
            "unknown logic state": {"logic_state": "CURIOUS"},
            "NUL in notes": {"observation_notes": chr(0)},
        },
        "missing_ids": ["00000000-0000-0000-0000-000000000000", "not-a-uuid"],
        "synthesized_log": VULCAN_SYNTHESIZED,
        "synthesized_escalation": VULCAN_ESCALATION,
        "created_values": VULCAN_SYNTHESIZED,
        "escalated_values": VULCAN_ESCALATION,
    },
    "romulan": {
        "faction": "ROMULAN",
        "runtime": "typescript/fastify",
        "table": "bronze.romulan_logs",
        "valid_log": ROMULAN_LOG,
        "invalid_logs": {
            "missing sector": {key: value for key, value in ROMULAN_LOG.items() if key != "sector"},
            "empty sector": {**ROMULAN_LOG, "sector": ""},
            "unknown cloak state": {**ROMULAN_LOG, "cloak_state": "VISIBLE"},
            "five decimals": {**ROMULAN_LOG, "subspace_drift": "0.00001"},
            "seven whole digits": {**ROMULAN_LOG, "subspace_drift": 1000000},
            "drift that is not a number": {**ROMULAN_LOG, "subspace_drift": "fast"},
            "telemetry not an object": {**ROMULAN_LOG, "telemetry": ["ping"]},
            "null telemetry": {**ROMULAN_LOG, "telemetry": None},
            "integer JavaScript would round": {**ROMULAN_LOG, "telemetry": {"reading": 2**53 + 1}},
            "number too large for a double": {**ROMULAN_LOG, "telemetry": {"reading": 10**400}},
            "supplied id": {**ROMULAN_LOG, "id": "5f0c1c1e-8f6a-4a57-9c55-0d4f4f7a2b11"},
        },
        "changes": {"cloak_state": "DISENGAGED", "subspace_drift": "1.5000"},
        "invalid_changes": {
            "no mutable field": {},
            "null cloak state": {"cloak_state": None},
            "immutable sector": {"sector": "Bajor"},
            "unknown cloak state": {"cloak_state": "VISIBLE"},
            "five decimals": {"subspace_drift": 0.00001},
            "null telemetry": {"telemetry": None},
        },
        "missing_ids": ["00000000-0000-0000-0000-000000000000", "not-a-uuid", "f" * 101],
        "synthesized_log": {"sector": "Gamma Quadrant", **ROMULAN_ESCALATION},
        "synthesized_escalation": ROMULAN_ESCALATION,
        "created_values": {"sector": "Gamma Quadrant", **ROMULAN_ESCALATED},
        "escalated_values": ROMULAN_ESCALATED,
    },
    "klingon": {
        "faction": "KLINGON",
        "runtime": "go/net-http",
        "table": "bronze.klingon_logs",
        "id_prefix": "KLG-",
        "valid_log": KLINGON_LOG,
        "invalid_logs": {
            "missing sector": {key: value for key, value in KLINGON_LOG.items() if key != "sector"},
            "empty house name": {**KLINGON_LOG, "house_name": ""},
            "threat 0": {**KLINGON_LOG, "threat_rating": 0},
            "threat 11": {**KLINGON_LOG, "threat_rating": 11},
            "fractional threat": {**KLINGON_LOG, "threat_rating": 7.5},
            "unknown honor status": {**KLINGON_LOG, "honor_status": "MEEK"},
            "missing battle_epoch": {key: value for key, value in KLINGON_LOG.items() if key != "battle_epoch"},
            "battle_epoch after year 9999": {**KLINGON_LOG, "battle_epoch": 253402300800},
            "id without the prefix": {**KLINGON_LOG, "id": "5f0c1c1e-8f6a-4a57-9c55-0d4f4f7a2b11"},
            "id in upper case": {**KLINGON_LOG, "id": "KLG-5F0C1C1E-8F6A-4A57-9C55-0D4F4F7A2B11"},
            "null id": {**KLINGON_LOG, "id": None},
            "wrong-case field": {**KLINGON_LOG, "Sector": "Bajor"},
        },
        "changes": {"threat_rating": 8, "honor_status": "DISHONORED"},
        "invalid_changes": {
            "no mutable field": {},
            "null honor status": {"honor_status": None},
            "immutable sector": {"sector": "Bajor"},
            "immutable house name": {"house_name": "House of Mogh"},
            "immutable id": {"id": "KLG-00000000-0000-0000-0000-000000000001"},
            "threat 11": {"threat_rating": 11},
            "battle_epoch before year 1": {"battle_epoch": -62135596801},
        },
        "missing_ids": ["KLG-00000000-0000-0000-0000-000000000000", "not-a-klingon-id"],
        "synthesized_log": KLINGON_SYNTHESIZED,
        "synthesized_escalation": KLINGON_ESCALATION,
        "created_values": KLINGON_SYNTHESIZED,
        "escalated_values": KLINGON_ESCALATION,
    },
    "cardassian": {
        "faction": "CARDASSIAN",
        "runtime": "java/spring-boot",
        "table": "bronze.cardassian_logs",
        "valid_log": CARDASSIAN_LOG,
        "invalid_logs": {
            "missing sector": {key: value for key, value in CARDASSIAN_LOG.items() if key != "sector"},
            "empty operative badge": {**CARDASSIAN_LOG, "operative_badge": ""},
            "numeric notes": {**CARDASSIAN_LOG, "interrogation_notes": 5},
            "clearance 0": {**CARDASSIAN_LOG, "clearance_level": 0},
            "clearance 11": {**CARDASSIAN_LOG, "clearance_level": 11},
            "fractional clearance": {**CARDASSIAN_LOG, "clearance_level": 7.5},
            "missing audit_hash": {key: value for key, value in CARDASSIAN_LOG.items() if key != "audit_hash"},
            "short audit_hash": {**CARDASSIAN_LOG, "audit_hash": "9f" * 31},
            "uppercase audit_hash": {**CARDASSIAN_LOG, "audit_hash": "9F" * 32},
            "unknown field": {**CARDASSIAN_LOG, "gul": "Dukat"},
        },
        "changes": {"clearance_level": 8, "interrogation_notes": "The subject recants."},
        "invalid_changes": {
            "no mutable field": {},
            "null notes": {"interrogation_notes": None},
            "empty notes": {"interrogation_notes": ""},
            "blank clearance": {"clearance_level": "", "interrogation_notes": "The subject sleeps."},
            "immutable sector": {"sector": "Bajor"},
            "immutable operative badge": {"operative_badge": "OB-1"},
            "clearance 11": {"clearance_level": 11},
            "audit_hash that is not hex": {"audit_hash": "z" * 64},
        },
        "missing_ids": ["999999999", "not-a-number"],
        "synthesized_log": {**CARDASSIAN_SYNTHESIZED, **CARDASSIAN_ESCALATION},
        "synthesized_escalation": CARDASSIAN_ESCALATION,
        "created_values": {**CARDASSIAN_SYNTHESIZED, **CARDASSIAN_ESCALATED},
        "escalated_values": CARDASSIAN_ESCALATED,
    },
    "federation": {
        "faction": "FEDERATION",
        "runtime": "csharp/aspnetcore",
        "table": "bronze.federation_logs",
        "valid_log": FEDERATION_LOG,
        "invalid_logs": {
            "missing sector": {key: value for key, value in FEDERATION_LOG.items() if key != "sector"},
            "empty directive code": {**FEDERATION_LOG, "directive_code": ""},
            "unknown alert condition": {**FEDERATION_LOG, "alert_condition": "MAUVE"},
            "missing logged_at": {key: value for key, value in FEDERATION_LOG.items() if key != "logged_at"},
            "logged_at without an offset": {**FEDERATION_LOG, "logged_at": "2369-04-12T08:30:00"},
            "hail not an object": {**FEDERATION_LOG, "hail_payload": ["on screen"]},
            "null hail": {**FEDERATION_LOG, "hail_payload": None},
            "unknown field": {**FEDERATION_LOG, "stardate": 1},
        },
        "changes": {"directive_code": "PRIME-2", "alert_condition": "YELLOW"},
        "invalid_changes": {
            "no mutable field": {},
            "null directive code": {"directive_code": None},
            "immutable sector": {"sector": "Bajor"},
            "immutable logged_at": {"logged_at": "2370-01-01T00:00:00Z"},
            "unknown alert condition": {"alert_condition": "MAUVE"},
        },
        "missing_ids": ["00000000-0000-0000-0000-000000000000", "not-a-uuid"],
        "synthesized_log": {"sector": "Gamma Quadrant", "logged_at": "2371-02-03T04:05:06Z", **FEDERATION_ESCALATION},
        "synthesized_escalation": FEDERATION_ESCALATION,
        "created_values": {"sector": "Gamma Quadrant", "logged_at": "2371-02-03T04:05:06Z", **FEDERATION_ESCALATION},
        "escalated_values": FEDERATION_ESCALATION,
    },
    "ferengi": {
        "faction": "FERENGI",
        "runtime": "python/fastapi",
        "table": "bronze.ferengi_logs",
        "valid_log": FERENGI_LOG,
        "invalid_logs": {
            "missing sector": {key: value for key, value in FERENGI_LOG.items() if key != "sector"},
            "empty summary": {**FERENGI_LOG, "summary": ""},
            "unknown contract state": {**FERENGI_LOG, "contract_state": "GIFTED"},
            "three decimals": {**FERENGI_LOG, "latinum_net": "1.005"},
            "fifteen digits": {**FERENGI_LOG, "latinum_net": "1234567890123.45"},
            "manifest not an object": {**FERENGI_LOG, "cargo_manifest": ["grubs"]},
            "unknown field": {**FERENGI_LOG, "profit_margin": 1},
        },
        "changes": {"latinum_net": "2000.00", "contract_state": "EXECUTED"},
        "invalid_changes": {
            "no mutable field": {},
            "null summary": {"summary": None},
            "immutable sector": {"sector": "Bajor"},
            "unknown contract state": {"contract_state": "GIFTED"},
        },
        "missing_ids": ["999999999", "not-a-number"],
        "synthesized_log": {"sector": "Gamma Quadrant", **FERENGI_ESCALATION},
        "synthesized_escalation": FERENGI_ESCALATION,
        "created_values": {"sector": "Gamma Quadrant", **FERENGI_ESCALATION, "latinum_net": "9800.25"},
        "escalated_values": {**FERENGI_ESCALATION, "latinum_net": "9800.25"},
    },
}
FACTION_PORTS = {
    "ferengi": 8081,
    "federation": 8082,
    "cardassian": 8083,
    "klingon": 8084,
    "romulan": 8085,
    "vulcan": 8086,
}
NODE_NAMES = ["1_LLM_SYNTHESIS", "2_TYPE_BOUNDARY", "3_DB_TRANSACTION", "4_BORG_ASSIMILATION"]
PROBLEM_KEYS = {"type", "title", "status", "detail", "trace_id"}


@dataclass
class Target:
    port: int
    profile: dict
    gemini: GeminiStub

    def send(self, method: str, path: str, body=None, headers: dict | None = None) -> Reply:
        return send(self.port, method, path, body, headers)

    def create(self) -> dict:
        reply = self.send("POST", "/logs", self.profile["valid_log"])
        expect("R-001", reply.status == 201, "create a log to test against")
        return reply.body

    def read(self, record: dict) -> Reply:
        return self.send("GET", f"/logs/{record['id']}")

    def simulate_create(self, query: str = "", headers: dict | None = None) -> Reply:
        self.gemini.answer(json.dumps(self.profile["synthesized_log"]))
        return self.send("POST", f"/simulate/create{query}", headers=headers)

    def simulate_escalation(self, record: dict, version: int, query: str = "", headers: dict | None = None) -> Reply:
        self.gemini.answer(json.dumps(self.profile["synthesized_escalation"]))
        return self.send("POST", f"/simulate/escalate/{record['id']}{query}", {"version": version}, headers)

    def counts(self) -> tuple[int, int]:
        """Rows in the faction table and audit entries for the faction."""
        row = query_postgres(
            f"SELECT (SELECT count(*) FROM {self.profile['table']}), "
            f"(SELECT count(*) FROM bronze.audit_events WHERE faction = '{self.profile['faction']}')"
        )[0]
        records, audits = row.split("|")
        return int(records), int(audits)

    def audit_trail(self, record: dict) -> list[str]:
        return query_postgres(
            "SELECT action, record_version, trace_id FROM bronze.audit_events "
            f"WHERE faction = '{self.profile['faction']}' AND entity_id = '{record['id']}' ORDER BY id"
        )


def expect_problem(requirement: str, reply: Reply, status: int, description: str) -> None:
    is_problem = (
        reply.status == status
        and reply.headers.get("Content-Type") == "application/problem+json"
        and PROBLEM_KEYS <= reply.body.keys()
        and reply.body["trace_id"] == reply.headers.get("X-Trace-Id")
    )
    got = "" if is_problem else f" (got {reply.status} {reply.body})"
    expect(requirement, is_problem, f"{description}: {status} problem{got}")


def includes(record: dict, values: dict) -> bool:
    return all(record[key] == value for key, value in values.items())


def r001_create(target: Target) -> None:
    reply = target.send("POST", "/logs", target.profile["valid_log"])
    created = reply.status == 201 and reply.body["version"] == 1 and bool(reply.body["id"])
    expect("R-001", created and includes(reply.body, target.profile["valid_log"]), "valid create returns id, version 1")
    before = target.counts()
    for name, invalid in target.profile["invalid_logs"].items():
        expect_problem("R-001", target.send("POST", "/logs", invalid), 422, f"create with {name}")
    expect("R-001", target.counts() == before, "invalid creates persist nothing")
    if "id_prefix" in target.profile:
        expect_caller_ids(target, reply.body["id"])


def expect_caller_ids(target: Target, generated: str) -> None:
    """For a faction whose id is text: the service generates it unless the caller supplies a new one."""
    prefix = target.profile["id_prefix"]
    expect("R-001", generated.startswith(prefix), f"a generated id starts with {prefix}")
    chosen = {**target.profile["valid_log"], "id": f"{prefix}{uuid.uuid4()}"}
    reply = target.send("POST", "/logs", chosen)
    expect("R-001", reply.status == 201 and reply.body["id"] == chosen["id"], "a supplied id is kept")
    before = target.counts()
    expect_problem("R-001", target.send("POST", "/logs", chosen), 409, "create with an id already in use")
    expect("R-001", target.counts() == before, "a duplicate id persists nothing")


def r002_read(target: Target) -> None:
    record = target.create()
    reply = target.read(record)
    expect("R-002", reply.status == 200 and reply.body == record, "read by id returns values and version")
    listing = target.send("GET", "/logs")
    expect("R-002", listing.status == 200 and record in listing.body, "list includes the log")
    for missing in target.profile["missing_ids"]:
        expect_problem("R-002", target.send("GET", f"/logs/{missing}"), 404, f"read id {missing}")


def r003_update(target: Target) -> None:
    record = target.create()
    changes = target.profile["changes"]
    reply = target.send("PATCH", f"/logs/{record['id']}", {"version": 1, **changes})
    updated = reply.status == 200 and reply.body["version"] == 2 and includes(reply.body, changes)
    expect("R-003", updated and reply.body["sector"] == record["sector"], "update at version 1 returns version 2")
    stale = target.send("PATCH", f"/logs/{record['id']}", {"version": 1, **changes})
    expect_problem("R-003", stale, 409, "update with stale version")
    for name, invalid in target.profile["invalid_changes"].items():
        rejected = target.send("PATCH", f"/logs/{record['id']}", {"version": 2, **invalid})
        expect_problem("R-003", rejected, 422, f"update with {name}")
    expect("R-003", target.read(record).body == reply.body, "rejected updates leave the log unchanged")


def r004_delete(target: Target) -> None:
    record = target.create()
    reply = target.send("DELETE", f"/logs/{record['id']}?version=1")
    deleted = {
        "status": "DELETED",
        "record_id": str(record["id"]),
        "version": 1,
        "trace_id": reply.headers.get("X-Trace-Id"),
    }
    expect("R-004", reply.status == 200 and reply.body == deleted, "delete at current version")
    expect_problem("R-004", target.read(record), 404, "read after delete")
    kept = target.create()
    target.send("PATCH", f"/logs/{kept['id']}", {"version": 1, **target.profile["changes"]})
    expect_problem("R-004", target.send("DELETE", f"/logs/{kept['id']}?version=1"), 409, "delete with stale version")
    expect_problem("R-004", target.send("DELETE", f"/logs/{kept['id']}"), 422, "delete without version")
    expect("R-004", target.read(kept).body["version"] == 2, "rejected deletes leave the log intact")


def expect_replay(target: Target, name: str, method: str, path: str, body=None) -> None:
    headers = {"Idempotency-Key": str(uuid.uuid4())}
    synthesized = "synthesized_escalation" if "escalate" in path else "synthesized_log"
    target.gemini.answer(json.dumps(target.profile[synthesized]))
    first = target.send(method, path, body, headers)
    before = (target.counts(), len(target.gemini.requests))
    second = target.send(method, path, body, headers)
    same = first.status < 300 and (second.status, second.body) == (first.status, first.body)
    expect("R-005", same, f"repeated {name} returns the original outcome")
    expect("R-005", (target.counts(), len(target.gemini.requests)) == before, f"repeated {name} does no new work")


def r005_idempotency(target: Target) -> None:
    valid = target.profile["valid_log"]
    patched, escalated, deleted = target.create(), target.create(), target.create()
    expect_replay(target, "create", "POST", "/logs", valid)
    expect_replay(target, "update", "PATCH", f"/logs/{patched['id']}", {"version": 1, **target.profile["changes"]})
    expect_replay(target, "delete", "DELETE", f"/logs/{deleted['id']}?version=1")
    expect_replay(target, "simulated create", "POST", "/simulate/create")
    expect_replay(target, "escalation", "POST", f"/simulate/escalate/{escalated['id']}", {"version": 1})
    headers = {"Idempotency-Key": str(uuid.uuid4())}
    target.send("POST", "/logs", valid, headers)
    before = target.counts()
    different = target.send("POST", "/logs", {**valid, "sector": "Deep Space Nine"}, headers)
    expect_problem("R-005", different, 422, "same key with a different payload")
    expect("R-005", target.counts() == before, "a mismatched key persists nothing")
    retry_headers = {"Idempotency-Key": str(uuid.uuid4())}
    target.gemini.fail(500)
    failed = target.send("POST", "/simulate/create", headers=retry_headers)
    retried = target.simulate_create(headers=retry_headers)
    expect("R-005", (failed.status, retried.status) == (502, 201), "a failed request can be retried with its key")


def r006_audit(target: Target) -> None:
    traces = [str(uuid.uuid4()) for _ in range(4)]
    created = target.send("POST", "/logs", target.profile["valid_log"], {"X-Trace-Id": traces[0]}).body
    patch = {"version": 1, **target.profile["changes"]}
    target.send("PATCH", f"/logs/{created['id']}", patch, {"X-Trace-Id": traces[1]})
    target.simulate_escalation(created, 2, headers={"X-Trace-Id": traces[2]})
    target.send("DELETE", f"/logs/{created['id']}?version=3", headers={"X-Trace-Id": traces[3]})
    expected = [f"CREATE|1|{traces[0]}", f"PATCH|2|{traces[1]}", f"ESCALATE|3|{traces[2]}", f"DELETE|3|{traces[3]}"]
    expect("R-006", target.audit_trail(created) == expected, "every mutation leaves one audit entry")
    synthesized = target.simulate_create(headers={"X-Trace-Id": traces[0]}).body["outcome"]["record"]
    expect("R-006", target.audit_trail(synthesized) == [f"CREATE|1|{traces[0]}"], "simulated create is audited")
    record = target.create()
    before = target.counts()
    path = f"/logs/{record['id']}"
    target.send("POST", "/logs", {**target.profile["valid_log"], "sector": ""})
    target.send("PATCH", path, {"version": 1})
    target.send("PATCH", path, {"version": 9, **target.profile["changes"]})
    target.send("DELETE", f"{path}?version=9")
    target.simulate_escalation(record, 9)
    expect("R-006", target.counts() == before, "rejected mutations leave no audit entry")


def r007_simulated_create(target: Target) -> None:
    reply = target.simulate_create()
    outcome = reply.body["outcome"]
    created = reply.status == 201 and outcome["status"] == "CREATED" and outcome["version"] == 1
    expect("R-007", created, "simulated create returns a version 1 record in a trace")
    expect("R-007", target.read(outcome["record"]).body == outcome["record"], "the synthesized record is persisted")
    expect("R-007", includes(outcome["record"], target.profile["created_values"]), "synthesized values are applied")
    unusable = {key: value for key, value in target.profile["synthesized_log"].items() if key != "sector"}
    failures = (
        ("service unavailable", lambda: target.gemini.fail(503), 503),
        ("rate limit", lambda: target.gemini.fail(429), 503),
        ("server error", lambda: target.gemini.fail(500), 502),
        ("dropped connection", target.gemini.drop, 503),
        ("text that is not JSON", lambda: target.gemini.answer("profit!"), 502),
        ("payload missing a field", lambda: target.gemini.answer(json.dumps(unusable)), 502),
    )
    before = target.counts()
    for name, arrange, status in failures:
        arrange()
        expect_problem("R-007", target.send("POST", "/simulate/create"), status, f"synthesis {name}")
    expect("R-007", target.counts() == before, "failed synthesis persists nothing")


def r008_simulated_escalation(target: Target) -> None:
    record = target.create()
    reply = target.simulate_escalation(record, 1)
    outcome = reply.body["outcome"]
    escalated = reply.status == 200 and outcome["status"] == "ESCALATED" and outcome["version"] == 2
    expect("R-008", escalated, "escalation at version 1 returns version 2 in a trace")
    expect("R-008", includes(outcome["record"], target.profile["escalated_values"]), "escalated values are applied")
    calls = len(target.gemini.requests)
    expect_problem("R-008", target.simulate_escalation(record, 1), 409, "escalation with stale version")
    missing = {"id": target.profile["missing_ids"][0]}
    expect_problem("R-008", target.simulate_escalation(missing, 1), 404, "escalation of a missing log")
    expect("R-008", len(target.gemini.requests) == calls, "doomed escalations spend no synthesis call")
    target.gemini.fail(500)
    failed = target.send("POST", f"/simulate/escalate/{record['id']}", {"version": 2})
    expect_problem("R-008", failed, 502, "escalation when synthesis fails")
    expect("R-008", target.read(record).body == outcome["record"], "rejected escalations leave the log unchanged")


def is_number(value) -> bool:
    # JSON has one number type, and some runtimes write a whole number of milliseconds without a decimal point.
    return type(value) in (int, float)


def is_uniform_trace(target: Target, reply: Reply, trace_id: str) -> bool:
    trace = reply.body
    nodes = trace["plan_nodes"]
    return (
        trace["trace_id"] == reply.headers.get("X-Trace-Id") == trace_id
        and trace["faction"] == target.profile["faction"]
        and trace["runtime"] == target.profile["runtime"]
        and is_number(trace["total_duration_ms"])
        and [node["node"] for node in nodes] == NODE_NAMES
        and all(is_number(node["duration_ms"]) for node in nodes)
        and nodes[3]["status"] == "QUEUED_FOR_MANUAL_BATCH"
    )


def r009_trace(target: Target) -> None:
    trace_id = str(uuid.uuid4())
    headers = {"X-Trace-Id": trace_id}
    created = target.simulate_create(headers=headers)
    expect("R-009", is_uniform_trace(target, created, trace_id), "simulated create trace")
    escalated = target.simulate_escalation(created.body["outcome"]["record"], 1, headers=headers)
    expect("R-009", is_uniform_trace(target, escalated, trace_id), "escalation trace")
    record = target.create()
    patch = {"version": 1, **target.profile["changes"]}
    with ThreadPoolExecutor(max_workers=2) as executor:
        attempts = [executor.submit(target.send, "PATCH", f"/logs/{record['id']}", patch, headers) for _ in range(2)]
    winner, loser = sorted((attempt.result() for attempt in attempts), key=lambda reply: reply.status)
    expect("R-009", (winner.status, loser.status) == (200, 409), "one concurrent update wins, one conflicts")
    echoed = winner.headers.get("X-Trace-Id") == loser.body["trace_id"] == trace_id
    expect("R-009", echoed, "both concurrent updates echo the shared trace id")


def r010_tokens(target: Target) -> None:
    created = target.simulate_create()
    escalated = target.simulate_escalation(created.body["outcome"]["record"], 1)
    for name, reply in (("create", created), ("escalation", escalated)):
        node = reply.body["plan_nodes"][0]
        tokens = (node["prompt_tokens"], node["completion_tokens"], node["max_output_tokens"])
        expect("R-010", tokens == (PROMPT_TOKENS, COMPLETION_TOKENS, 512), f"{name} trace reports token counts")
    config = target.gemini.requests[-1]["generationConfig"]
    bounded = config["maxOutputTokens"] == 512 and config["thinkingConfig"] == {"thinkingLevel": "minimal"}
    expect("R-010", bounded and "responseJsonSchema" in config, "synthesis is requested with the ceiling and schema")
    record = target.create()
    before = target.counts()
    target.gemini.answer('{"summary": "cut o', finish_reason="MAX_TOKENS")
    truncated = target.send("POST", "/simulate/create")
    expect_problem("R-010", truncated, 502, "truncated create")
    truncated = target.send("POST", f"/simulate/escalate/{record['id']}", {"version": 1})
    expect_problem("R-010", truncated, 502, "truncated escalation")
    expect("R-010", target.counts() == before and target.read(record).body == record, "truncation persists nothing")


def r015_diagnostics(target: Target) -> None:
    deltas = []
    for query in ("", "?explain=true"):
        records, audits = target.counts()
        reply = target.simulate_create(query)
        after_records, after_audits = target.counts()
        deltas.append((after_records - records, after_audits - audits))
    persistence = reply.body["plan_nodes"][2]
    expect("R-015", "Plan" in persistence.get("query_plan", [{}])[0], "explained create carries a query plan")
    expect("R-015", deltas == [(1, 1), (1, 1)], "explained create persists no extra rows")
    record = reply.body["outcome"]["record"]
    records, audits = target.counts()
    escalated = target.simulate_escalation(record, 1, "?explain=true")
    persistence = escalated.body["plan_nodes"][2]
    expect("R-015", "Plan" in persistence.get("query_plan", [{}])[0], "explained escalation carries a query plan")
    unchanged = target.counts() == (records, audits + 1) and escalated.body["outcome"]["version"] == 2
    expect("R-015", unchanged, "explained escalation mutates exactly once")


def expect_healthy(target: Target, description: str) -> None:
    reply = target.send("GET", "/health")
    expect("R-014", reply.status == 200 and reply.body == {"status": "healthy"}, description)


def restart_postgres() -> None:
    run_compose(["restart", "postgres"])
    run_compose(["up", "-d", "--wait", "postgres"])


def r014_health(target: Target) -> None:
    expect_healthy(target, "healthy with Postgres up")
    run_compose(["stop", "postgres"])
    try:
        expect_problem("R-014", target.send("GET", "/health"), 503, "health with Postgres stopped")
    finally:
        run_compose(["up", "-d", "--wait", "postgres"])
    expect_healthy(target, "healthy as soon as Postgres is reachable again")
    restart_postgres()
    expect_healthy(target, "healthy after a restart the service did not observe")
    restart_postgres()
    first_read = target.send("GET", "/logs")
    expect("R-002", first_read.status == 200, "the first read after an unobserved restart succeeds")


# Health runs last because it stops the database.
TEST_GROUPS = (
    r001_create,
    r002_read,
    r003_update,
    r004_delete,
    r005_idempotency,
    r006_audit,
    r007_simulated_create,
    r008_simulated_escalation,
    r009_trace,
    r010_tokens,
    r015_diagnostics,
    r014_health,
)


def run_suite(faction: str, port: int) -> None:
    gemini = GeminiStub()
    target = Target(port, PROFILES[faction], gemini)
    target.simulate_create()
    expect("SETUP", bool(gemini.requests), f"service uses the stub (GEMINI_API_BASE_URL=http://127.0.0.1:{STUB_PORT})")
    for group in TEST_GROUPS:
        group(target)
    gemini.shutdown()
    # Frees the port for the next faction; Windows would otherwise let a second stub bind beside this one.
    gemini.server_close()
    print(f"{faction}: all {len(TEST_GROUPS)} test groups passed")
