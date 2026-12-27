"""One agent cycle (doc 06 "Runtime" cycle order, "Failure handling", "Monitoring and cost").

    edge\\.venv\\Scripts\\python.exe -m agent.run --target {dev,prod} [--limit N] [--env PATH] [--no-ping]

The ForceAgent scheduled task runs this hourly. A cycle: take logs/agent.lock (exit 0 if held); skip the 03:xx UTC hour and any cycle
in which Job 1 is running (both still ping S4: the agent is alive); repair, then poll; for each incident build the context from three
reads, let the model decide, write the decision with a MERGE and mark the incident processed. A failure on one incident is logged
and the cycle moves on; an unhandled error pings S4 with /fail and exits 1. The S4 ping URL is AGENT_PING_S4_URL in .env.agent and is
never printed or logged. See agent/loop.py for the decision loop and agent/queries.py for the SQL.
"""
import argparse
import json
import logging
import os
import sys
import time
import traceback
from datetime import datetime, timedelta, timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path
from urllib.parse import urlparse

from agent import jobs, queries
from agent.budget import BudgetExhausted, CallBudget
from agent.config import (AGENT_EPOCH, DEBOUNCE_SECONDS, ENV_KEYS, JOB1_ID, MAX_INCIDENTS_PER_RUN, MIN_FIRST_SEEN_AGE_MINUTES, PING_KEY, POLL_LIMIT,
                          ROOT, RUN_ENV_KEYS, load_env)
from agent.context import build_context
from agent.dbsql import StatementClient, StatementError, iso_z, parse_timestamp
from agent.distance import released_at
from agent.gemini import GeminiClient, GeminiPermanent, GeminiUnavailable
from agent.lock import AlreadyRunning, InstanceLock
from agent.loop import decide
from agent.seen import SeenStore
from agent.ulid import ulid_now
sys.path.insert(0, str(ROOT / "ingest" / "bridge"))      # files_api: the one outbound HTTP path

import files_api  # noqa: E402

LOG_PATH = ROOT / "logs" / "agent.log"
LOCK_PATH = ROOT / "logs" / "agent.lock"
START_PATH = ROOT / "logs" / "agent_last_start.txt"
JOB1_RUN_PATH = ROOT / "logs" / "agent_last_job1_prod.txt"      # the Job 1 run id the last successful prod poll followed (doc 06 "Runtime")
DECISIONS_PATH = ROOT / "logs" / "agent_decisions.ndjson"
QUOTA_WINDOW_HOUR_UTC = 3
CYCLE_SECONDS = 30 * 60
JOB1_WAIT_SECONDS = 10 * 60          # how long a cycle waits for a running Job 1 before it skips (doc 06 "Runtime")
JOB1_POLL_SECONDS = 30
LOCK_WAIT_SECONDS = 30               # how long a start waits for agent.lock (held by ForceServe's probe or a manual deploy) before it skips
LOCK_POLL_SECONDS = 2
PING_TIMEOUT_SECONDS = 10
LOG_MAX_BYTES, LOG_BACKUPS = 1_000_000, 3
MAX_PERMANENT_ERROR_CYCLES = 3


# ---- pings ----------------------------------------------------------------------------------------------------------
def make_pinger(url, *, opener, log, name="agent: S4"):
    """ping(kind) for kind "success" or "fail". A failed ping is logged (without the URL) and never raises. url None disables.
    `name` starts the failure line: "agent: S4" here, "S5" for serving.publish ("<name> ping failed (<exception class>)")."""
    def ping(kind):
        if not url:
            return
        target = url if kind == "success" else url.rstrip("/") + "/fail"
        try:
            status, _ = files_api.http_request("GET", target, timeout=PING_TIMEOUT_SECONDS, opener=opener)
            if not 200 <= status < 300:
                log(f"{name} ping failed (HTTP {status})")
        except Exception as e:
            log(f"{name} ping failed ({type(e).__name__})")
    return ping


def valid_ping_url(value):
    parsed = urlparse((value or "").strip())
    return parsed.scheme == "https" and bool(parsed.netloc)


# ---- one cycle ------------------------------------------------------------------------------------------------------
def build_row(context, decision, decided_at, deployment_id, decided_by="yoda_agent"):
    """The dict queries.write_decision takes. released_at is set only for a deploy. decided_by is 'yoda_agent' unless the caller says otherwise
    (serving.deploy passes 'user')."""
    eta = decision.eta_hours
    return {
        "deployment_id": deployment_id, "disturbance_id": context["disturbance_id"], "decided_by": decided_by,
        "decision": decision.decision, "jedi_ids": list(decision.jedi_ids), "starship_id": decision.starship_id,
        "eta_hours": eta, "released_at": released_at(decided_at, eta) if decision.decision == "deploy" else None,
        "rationale": decision.rationale, "context_snapshot": context, "signature_at_decision": context.get("signature"),
        "model": decision.model, "decision_latency_ms": decision.decision_latency_ms,
        "guardrail_overrides": decision.guardrail_overrides, "decided_at": decided_at,
    }


def decision_record(row, decision):
    """One line for logs/agent_decisions.ndjson: the row without the context, plus the usage."""
    record = {k: v for k, v in row.items() if k != "context_snapshot"}
    for key in ("released_at", "decided_at"):
        if record[key] is not None:
            record[key] = iso_z(record[key])
    record.update(model_calls=decision.model_calls, prompt_tokens=decision.prompt_tokens, output_tokens=decision.output_tokens,
                  thought_tokens=decision.thought_tokens, cost_usd=decision.cost_usd)
    return record


def merge_inserted(rows):
    """num_inserted_rows from a MERGE's result (the statement API returns it as a "0" or "1" string), as an int; None when the result has no
    count or it does not parse. serving.deploy uses the same reading."""
    first = rows[0] if rows and isinstance(rows[0], dict) else None
    value = first.get("num_inserted_rows") if first else None
    try:
        return None if value is None else int(value)
    except (TypeError, ValueError):
        return None


def append_ndjson(path, record):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "ab") as f:
        f.write((json.dumps(record, sort_keys=True, ensure_ascii=True) + "\n").encode("ascii"))


def debounced(stamp_path, now, window=DEBOUNCE_SECONDS):
    """True when stamp_path holds a UTC time from 0 up to `window` seconds before `now` (a start under a minute ago: Task Scheduler
    sometimes launches a task twice, about 2 s apart). A missing, unreadable, corrupt or future-dated stamp is False: carry on."""
    try:
        last = parse_timestamp(Path(stamp_path).read_text(encoding="ascii"))
    except (OSError, ValueError):
        return False
    return timedelta(0) <= now - last < timedelta(seconds=window)


def write_start_stamp(stamp_path, now):
    """Record `now` as this task's start, atomically (a temp file in the same folder, then os.replace). A write failure is ignored: the
    debounce is best effort and must never stop a run."""
    stamp_path = Path(stamp_path)
    temp = stamp_path.with_name(stamp_path.name + ".tmp")
    try:
        temp.write_text(iso_z(now) + "\n", encoding="ascii")
        os.replace(temp, stamp_path)
    except OSError:
        pass


def read_job1_run(path):
    """The Job 1 run id the last successful poll followed, as text; None when the file is missing or unreadable."""
    try:
        return Path(path).read_text(encoding="ascii").strip() or None
    except (OSError, ValueError):
        return None


def write_job1_run(path, run_id):
    """Record run_id atomically (a temp file in the same folder, then os.replace). A write failure is ignored: the next cycle polls again."""
    path = Path(path)
    temp = path.with_name(path.name + ".tmp")
    try:
        temp.write_text(f"{run_id}\n", encoding="ascii")
        os.replace(temp, path)
    except OSError:
        pass


def poll_gate(target, latest_run, run_path):
    """(gate, run_id): whether this cycle polls the warehouse (doc 06 "Runtime"). gate is dev (dev always polls), new_run (Job 1 has a
    successful run the last poll did not follow), none (no run to compare: poll and let the warehouse answer) or no_new_run (skip).
    An incident waiting out its human-first window does not make a poll: it is decided at the first cycle after a new Job 1 run that finds it
    at least MIN_FIRST_SEEN_AGE_MINUTES old, so with Job 1 every 2 hours, two hours after it was first seen. run_id is the run to record after
    a successful poll, or None. latest_run() is jobs.latest_successful_run; its JobsApiError propagates."""
    if target != "prod":
        return "dev", None
    if latest_run is None:
        return "none", None
    latest = latest_run()
    if latest is None:
        return "none", None
    run_id = str(latest[0])
    if read_job1_run(run_path) != run_id:
        return "new_run", run_id
    return "no_new_run", run_id


def first_seen(stored, disturbance_id):
    """The recorded first-seen time of an id as a datetime, or None if it has none (or an unreadable one)."""
    entry = stored.get(disturbance_id)
    stamp = entry[0] if isinstance(entry, tuple) else entry
    try:
        return parse_timestamp(stamp)
    except (TypeError, ValueError, AttributeError):
        return None


def _select_eligible_incidents(ids, seen, cycle_start, limit, log):
    # Human-first window (doc 06): an id is decided only in a cycle after the one that first polled it.
    entries = seen.load_entries(log)
    new = [i for i in ids if first_seen(entries, i) is None]
    for i in new:
        entries[i] = (iso_z(cycle_start), 0)
    # At least MIN_FIRST_SEEN_AGE_MINUTES old, not merely earlier: a second launch seconds after the first must not find the id eligible.
    cutoff = cycle_start - timedelta(minutes=MIN_FIRST_SEEN_AGE_MINUTES)
    eligible = [
        i for i in ids
        if entries[i][1] < MAX_PERMANENT_ERROR_CYCLES and first_seen(entries, i) <= cutoff
    ]
    to_decide = eligible[:min(limit or MAX_INCIDENTS_PER_RUN, MAX_INCIDENTS_PER_RUN)]
    if len(ids) < POLL_LIMIT:
        entries = {k: v for k, v in entries.items() if k in set(ids)}
    else:
        log(f"agent: poll full ({POLL_LIMIT} incidents); the first-seen store is not pruned")
    seen.save_entries(entries)
    return new, to_decide, entries


def _decide_and_write_incident(disturbance_id, *, target, db, gemini, budget, job1_check, clock, monotonic,
                               decide_fn, ulid_fn, log):
    context_rows = db.read(*queries.context(target, disturbance_id))
    jedi_rows = db.read(*queries.available_jedi(target))
    ship_rows = db.read(*queries.available_starships(target))
    if not context_rows:
        log(f"agent: incident {disturbance_id} has no context row; skipped")
        return "skip", None
    context = build_context(context_rows[0], jedi_rows, ship_rows)
    decision = decide_fn(context, gemini, budget, monotonic=monotonic)
    active, reason = job1_check()
    if active:
        log(f"agent: Job 1 check before writing incident {disturbance_id}: {reason}; nothing more is written this cycle")
        return "stop", reason
    row = build_row(context, decision, clock(), ulid_fn())
    merged = db.write(*queries.write_decision(target, row))
    return "merged", (row, decision, merged)


def _record_merge_outcome(disturbance_id, row, decision, merged, *, target, db, decisions_path, log, totals):
    totals["model_calls"] += decision.model_calls                 # the model was called whatever the MERGE did
    totals["prompt"] += decision.prompt_tokens
    totals["output"] += decision.output_tokens
    totals["thought"] += decision.thought_tokens
    totals["cost"] += decision.cost_usd
    inserted = merge_inserted(merged)
    if inserted is None:
        log(f"agent: incident {disturbance_id}: merge_result_unknown; not counted as decided and not marked")
        return
    if inserted == 0:
        # A decision for this incident already existed (or a retried MERGE found its own first attempt): nothing new was written, so no
        # fresh decision is logged and nothing is marked; the next cycle's repair marks the incident if it needs it.
        log(f"agent: incident {disturbance_id}: decision=merge_noop (the MERGE inserted no row)")
        append_ndjson(decisions_path, dict(decision_record(row, decision), outcome="merge_noop"))
        return
    totals[decision.decision] += 1
    append_ndjson(decisions_path, decision_record(row, decision))
    log(f"agent: incident {disturbance_id}: {decision.decision}" +
        (f" ({', '.join(decision.jedi_ids)} on {decision.starship_id})" if decision.decision == "deploy" else ""))
    try:
        db.write(*queries.mark(target, disturbance_id))
    except StatementError as e:
        log(f"agent: incident {disturbance_id}: mark failed ({type(e).__name__}); the next cycle's repair will fix it")


def _finalize_cycle_summary(*, target, ids, to_decide, new, statements, totals, budget, started, monotonic,
                            degraded, stop_reason, waited_s, gate, log):
    decided = totals["deploy"] + totals["stand_down"]
    summary = {
        "target": target, "polled": len(ids), "decided": decided, "deploy": totals["deploy"], "stand_down": totals["stand_down"],
        "left": len(ids) - decided, "new": len(new), "deferred": len(ids) - len(to_decide), "statements": statements,
        "model_calls": totals["model_calls"], "http_attempts": budget.used, "prompt_tokens": totals["prompt"],
        "output_tokens": totals["output"], "thought_tokens": totals["thought"], "cost_usd": totals["cost"],
        "duration_s": round(monotonic() - started, 1), "degraded": "true" if degraded else "false",
        "stop_reason": stop_reason, "waited_s": waited_s, "gate": gate,
    }
    log("agent: cycle target={target} polled={polled} decided={decided} (deploy={deploy} stand_down={stand_down}) left={left} "
        "new={new} deferred={deferred} statements={statements} model_calls={model_calls} http_attempts={http_attempts} "
        "tokens={prompt_tokens}/{output_tokens}/{thought_tokens} cost_usd={cost_usd:.6f} duration_s={duration_s} "
        "degraded={degraded} waited_s={waited_s} gate={gate}".format(**summary))
    return summary


def _record_permanent_error(disturbance_id, kind, entries, seen, log):
    first_ts, count = entries[disturbance_id]
    count += 1
    entries[disturbance_id] = (first_ts, count)
    seen.save_entries(entries)
    log(f"agent: incident {disturbance_id}: a permanent model error ({kind}); nothing written; the cycle is degraded")
    if count >= MAX_PERMANENT_ERROR_CYCLES:
        log(f"agent: incident {disturbance_id}: stopped retrying after {count} permanent model error cycles; left undecided")


def run_cycle(*, target, limit, db, gemini, budget, job1_check, clock, monotonic, log, decisions_path, seen, decide_fn=decide,
              ulid_fn=ulid_now, epoch=AGENT_EPOCH, waited_s=0, gate="dev"):
    """Steps d to f of the cycle. Returns the summary dict (it is also logged). summary["stop_reason"] is "job1_running" or
    "jobs_api_error" when the Job 1 re-check before a write stopped the cycle; summary["degraded"] is True after a permanent model
    error. Both make the caller's ping differ (see run_guarded)."""
    started = monotonic()
    cycle_start = parse_timestamp(iso_z(clock()))       # the cycle's start, to the millisecond (the precision of the store)
    statements_before = db.statements
    needed = db.read(*queries.repair_needed(target))
    if needed and int(needed[0]["n"]) > 0:
        db.write(*queries.repair(target))
    ids = [r["disturbance_id"] for r in db.read(*queries.poll(target, epoch, POLL_LIMIT))]
    new, to_decide, entries = _select_eligible_incidents(ids, seen, cycle_start, limit, log)
    totals = {"deploy": 0, "stand_down": 0, "model_calls": 0, "prompt": 0, "output": 0, "thought": 0, "cost": 0.0}
    degraded, stop_reason = False, None

    for disturbance_id in to_decide:
        if monotonic() - started >= CYCLE_SECONDS:
            log(f"agent: the cycle has run {CYCLE_SECONDS // 60} minutes; no new incident is started")
            break
        try:
            outcome, payload = _decide_and_write_incident(
                disturbance_id, target=target, db=db, gemini=gemini, budget=budget, job1_check=job1_check,
                clock=clock, monotonic=monotonic, decide_fn=decide_fn, ulid_fn=ulid_fn, log=log)
        except GeminiPermanent as e:
            degraded = True
            _record_permanent_error(disturbance_id, e.kind, entries, seen, log)
            continue
        except GeminiUnavailable as e:
            log(f"agent: incident {disturbance_id}: the model was unavailable ({e.kind}); nothing written")
            continue
        except BudgetExhausted as e:
            log(f"agent: {e}; stopping the cycle")
            break
        except StatementError as e:
            log(f"agent: incident {disturbance_id}: a statement failed ({type(e).__name__}); not marked")
            continue
        if outcome == "stop":
            stop_reason = payload
            break
        if outcome == "merged":
            _record_merge_outcome(disturbance_id, *payload, target=target, db=db,
                                  decisions_path=decisions_path, log=log, totals=totals)

    return _finalize_cycle_summary(
        target=target, ids=ids, to_decide=to_decide, new=new, statements=db.statements - statements_before,
        totals=totals, budget=budget, started=started, monotonic=monotonic, degraded=degraded,
        stop_reason=stop_reason, waited_s=waited_s, gate=gate, log=log)


def cycle_ping_kind(summary):
    """"fail" after a permanent model error or a Jobs API error during the cycle, else "success" (a Job 1 run in progress is normal)."""
    return "fail" if summary["degraded"] == "true" or summary["stop_reason"] == "jobs_api_error" else "success"


def wait_for_job1(job1_check, *, sleep, wait_seconds, poll_seconds):
    """(active, reason, waited_s): the start-of-cycle Job 1 check, repeated every poll_seconds for up to wait_seconds while Job 1 is running.
    A Jobs API error ends the wait at once (reason jobs_api_error), exactly as it ends an ordinary check."""
    active, reason = job1_check()
    waited = 0
    while active and reason == "job1_running" and waited < wait_seconds:
        sleep(poll_seconds)
        waited += poll_seconds
        active, reason = job1_check()
    return active, reason, waited


def run_guarded(*, target, limit, lock_path, db, gemini, budget, job1_check, ping, clock, monotonic, log, decisions_path, seen,
                decide_fn=decide, ulid_fn=ulid_now, epoch=AGENT_EPOCH, sleep=time.sleep, job1_wait=JOB1_WAIT_SECONDS,
                job1_poll=JOB1_POLL_SECONDS, start_path=None, latest_run=None, job1_run_path=None, lock_factory=InstanceLock,
                lock_wait=LOCK_WAIT_SECONDS, lock_poll=LOCK_POLL_SECONDS):
    """Steps a to c and g: the lock, the start debounce, the quota window, the Job 1 check (waiting for a running Job 1 for up to job1_wait
    seconds, polling every job1_poll), and the S4 ping. Returns the exit code. S4: success, or /fail after a Jobs API error, a permanent
    model error or a crash. start_path (logs\\agent_last_start.txt): when given, a start less than DEBOUNCE_SECONDS after the previous one
    logs "debounced" and exits 0 with no ping, no Jobs call and no statement; otherwise this start is recorded.
    The poll gate (prod only; see poll_gate): after the Job 1 check, latest_run() names Job 1's newest successful run. A run other than the one in
    job1_run_path means poll (an incident waiting out its window is decided at the next cycle after a new run); otherwise the cycle ends with decision=no_new_run, a success ping and no
    statement. job1_run_path is written, atomically, only after a cycle whose poll succeeded. A JobsApiError ends the cycle like the Job 1 check's."""
    lock = lock_factory(lock_path)
    waited_for_lock = 0
    while True:
        try:
            lock.acquire()
            break
        except AlreadyRunning:
            if waited_for_lock >= lock_wait:           # agent.lock has three holders (this agent, ForceServe's probe, a manual deploy): wait, then skip
                log(f"agent: decision=skip_lock_held (agent.lock was held for {waited_for_lock} s); no warehouse call")
                return 0
            sleep(lock_poll)
            waited_for_lock += lock_poll
    try:
        if start_path is not None:
            started = clock()
            if debounced(start_path, started):
                log(f"agent: debounced; the previous start was less than {DEBOUNCE_SECONDS} s ago")
                return 0
            write_start_stamp(start_path, started)
        if clock().hour == QUOTA_WINDOW_HOUR_UTC:
            log("agent: quota window (03:xx UTC); skipping the cycle")
            ping("success")
            return 0
        active, reason, waited = wait_for_job1(job1_check, sleep=sleep, wait_seconds=job1_wait, poll_seconds=job1_poll)
        if active:
            log(f"agent: skipping the cycle: {reason}" + (f" (waited {waited} s)" if waited else ""))
            ping("fail" if reason == "jobs_api_error" else "success")
            return 0
        try:
            gate, run_id = poll_gate(target, latest_run, job1_run_path)
        except jobs.JobsApiError:
            log("agent: skipping the cycle: jobs_api_error (the latest Job 1 run could not be read)")
            ping("fail")
            return 0
        if gate == "no_new_run":
            log(f"agent: cycle target={target} decision=no_new_run gate={gate} statements=0 (Job 1 run {run_id} was already polled)")
            ping("success")
            return 0
        summary = run_cycle(target=target, limit=limit, db=db, gemini=gemini, budget=budget, job1_check=job1_check, clock=clock,
                            monotonic=monotonic, log=log, decisions_path=decisions_path, seen=seen, decide_fn=decide_fn,
                            ulid_fn=ulid_fn, epoch=epoch, waited_s=waited, gate=gate)
        if run_id is not None and job1_run_path is not None:      # run_cycle returned, so its poll succeeded
            write_job1_run(job1_run_path, run_id)
        ping(cycle_ping_kind(summary))
        return 0
    except Exception:
        log("agent: the cycle failed:\n" + traceback.format_exc())
        ping("fail")
        return 1
    finally:
        lock.release()


def _positive_limit(value):
    try:
        parsed = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"invalid int value: {value!r}") from None
    if parsed < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return parsed


def resolve_epoch(target, epoch_text):
    """AGENT_EPOCH, or the --epoch override as an aware UTC datetime. The override is for dev runs only: with prod it raises
    ValueError, so a production cycle can never be pointed at older incidents."""
    if epoch_text is None:
        return AGENT_EPOCH
    if target != "dev":
        raise ValueError("--epoch is allowed only with --target dev")
    moment = datetime.fromisoformat(epoch_text.strip().replace("Z", "+00:00"))
    return moment.replace(tzinfo=timezone.utc) if moment.tzinfo is None else moment.astimezone(timezone.utc)


# ---- command line ---------------------------------------------------------------------------------------------------
def configure_logging(path=LOG_PATH):
    logger = logging.getLogger("agent")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(path, maxBytes=LOG_MAX_BYTES, backupCount=LOG_BACKUPS, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)sZ %(message)s", "%Y-%m-%dT%H:%M:%S"))
        handler.formatter.converter = time.gmtime
        logger.addHandler(handler)
    return logger


def main(argv=None):
    parser = argparse.ArgumentParser(prog="agent.run")
    parser.add_argument("--target", required=True, choices=("dev", "prod"))
    parser.add_argument("--limit", type=_positive_limit, default=None)
    parser.add_argument("--env", default=str(ROOT / ".env.agent"))
    parser.add_argument("--no-ping", action="store_true")
    parser.add_argument("--epoch", default=None, help="ISO 8601; dev only: overrides AGENT_EPOCH for this run")
    args = parser.parse_args(argv)

    logger = configure_logging()
    log = logger.info
    ping = make_pinger(None, opener=None, log=log)       # disabled until the URL is known
    try:
        try:
            epoch = resolve_epoch(args.target, args.epoch)
        except ValueError as e:
            log(f"agent: {e}")
            print(f"agent: {e}")
            return 2
        if args.epoch is not None:
            log(f"agent: epoch override {iso_z(epoch)} (dev only)")
        opener = files_api.default_opener            # urlopen with the project TLS context (partial chains allowed)
        try:
            env = load_env(args.env, required=ENV_KEYS if args.no_ping else RUN_ENV_KEYS)
            url = None if args.no_ping else env[PING_KEY]
            if url is not None and not valid_ping_url(url):
                raise ValueError(f"{PING_KEY} is not an https URL")
        except Exception as e:
            log(f"agent: configuration problem: {e}")
            return 2
        ping = make_pinger(url, opener=opener, log=log)

        budget = CallBudget(20)
        db = StatementClient(env["DATABRICKS_HOST"], env["DATABRICKS_TOKEN"], env["DATABRICKS_WAREHOUSE_ID"], opener=opener,
                             sleep=time.sleep, monotonic=time.monotonic)
        gemini = GeminiClient(env["GEMINI_API_KEY"], env["INFERENCE_MODEL"], opener=opener, sleep=time.sleep,
                              monotonic=time.monotonic, budget=budget)
        return run_guarded(
            target=args.target, limit=args.limit, lock_path=LOCK_PATH, db=db, gemini=gemini, budget=budget,
            job1_check=lambda: jobs.job1_active(env["DATABRICKS_HOST"], env["DATABRICKS_TOKEN"], opener=opener),
            ping=ping, clock=lambda: datetime.now(timezone.utc), monotonic=time.monotonic,
            log=log, decisions_path=DECISIONS_PATH, seen=SeenStore(ROOT / "logs" / f"agent_seen_{args.target}.json"), epoch=epoch,
            start_path=START_PATH,
            latest_run=lambda: jobs.latest_successful_run(env, JOB1_ID, opener=opener), job1_run_path=JOB1_RUN_PATH)
    except Exception:
        log("agent: the run failed:\n" + traceback.format_exc())
        ping("fail")
        return 1


if __name__ == "__main__":
    sys.exit(main())
