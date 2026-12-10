SLICES_PER_SESSION = 3
MAX_STRIKES = 3
PAUSE_ADVICE = {
    "HANDOFF_REQUIRED": "run /clear or start a new session",
    "APPROVAL_REQUIRED": "the developer must run approve",
    "ESCALATED": "run reset",
}
CLOSE_OUT_STATUSES = {
    "5a": ("APPROVAL_REQUIRED",), "6a": ("APPROVAL_REQUIRED",),
    "5b": ("HANDOFF_REQUIRED", "READY"), "6b": ("HANDOFF_REQUIRED", "READY"),
}


def pause_message(state):
    status, advice = state["status"], PAUSE_ADVICE[state["status"]]
    if status != "ESCALATED":
        return f"PAUSED {status}: {advice}"
    return f"ESCALATED {state['active_stage']} {state['target_id']}: {state['last_error']}; {advice}"


def arm(state, stage, target_id):
    return {
        **state,
        "status": "READY",
        "active_stage": stage,
        "target_id": target_id,
        "stage_session": state["session_id"],
        "consecutive_failures": 0,
        "tree_fingerprint": None,
        "approved_ids": [] if stage in ("5a", "6a") else state["approved_ids"],  # a new review needs its own approval
    }


def record_failure(state, reason, fingerprint):
    """A failed check strikes only when the tree changed since the last check; the third strike escalates (R-005)."""
    unchanged = fingerprint == state["tree_fingerprint"]
    state = {**state, "tree_fingerprint": fingerprint}
    if unchanged:
        return state, 1, [], False
    failures = state["consecutive_failures"] + 1
    state = {**state, "consecutive_failures": failures, "last_error": reason}
    if failures < MAX_STRIKES:
        return state, 1, [], True
    return {**state, "status": "ESCALATED"}, 2, [(state["target_id"], "ESCALATED", reason)], True


def after_check(state, violations, unit_done, next_unit, head, fingerprint, findings=None, log_changed=False):
    """New state, DC-01 exit code, (target, result, detail) status.log events, and whether a strike was added.

    findings is a review report's finding count once its Gate report section exists, else None (R-011).
    In 5b and 6b, head is the hash of the commit that applied the target, and log_changed says the log is uncommitted.
    """
    state = {**state, "stage_session": state["session_id"]}
    if state["status"] != "READY":
        return state, 1 if violations else 0, [], False
    if violations:
        return record_failure(state, violations[0], fingerprint)
    state = {**state, "consecutive_failures": 0, "tree_fingerprint": fingerprint}
    if findings is not None and not state["close_out"] and not state["approved_ids"]:
        return {**state, "status": "APPROVAL_REQUIRED"}, 2, [(state["target_id"], "APPROVAL", f"{findings} findings")], False
    if state["active_stage"] in ("5b", "6b"):
        return finish_finding(state, unit_done, next_unit, head, log_changed)
    if state["active_stage"] != "4" or not unit_done:
        return state, 0, [], False
    finished = state["target_id"]
    slices = state["slices_in_session"] + 1
    state = {**state, "slices_in_session": slices, "target_id": next_unit}
    events = [(finished, "SLICE_DONE", f"head={head}")]
    if slices < SLICES_PER_SESSION:
        return state, 0, events, False
    events.append((finished, "HANDOFF", f"{SLICES_PER_SESSION} slices in session"))
    return {**state, "status": "HANDOFF_REQUIRED"}, 2, events, False


def finish_finding(state, unit_done, next_unit, commit, log_changed):
    """A passing 5b or 6b check: log an applied finding, move on, and end the batch once the log commit lands (R-004, R-008)."""
    finished, events = state["target_id"], []
    if unit_done:
        if commit:
            events.append((finished, "FINDING_DONE", commit))
        state = {**state, "target_id": next_unit}
    if next_unit or state["close_out"] or log_changed:
        return state, 0, events, False
    events.append((finished, "HANDOFF", "batch end"))
    return {**state, "status": "HANDOFF_REQUIRED"}, 2, events, False


def new_session(state):
    """Clear a HANDOFF_REQUIRED lock and the session's slice counter (R-004)."""
    status = state["status"]
    if status == "HANDOFF_REQUIRED":
        status = "READY" if state["active_stage"] else "IDLE"
    return {**state, "status": status, "slices_in_session": 0, "stage_session": None}


def reset(state):
    """ESCALATED returns to READY with no strikes; any other status returns to IDLE (R-005, R-009)."""
    if state["status"] == "ESCALATED":
        return {**state, "status": "READY", "consecutive_failures": 0, "last_error": None}
    return {**state, "status": "IDLE", "close_out": False, "approved_ids": [], "target_id": None}


def cross_stage_lock(state, stage):
    """HANDOFF_REQUIRED when the session that ran another stage asks to start a review or execute stage, else None (R-004, D-010)."""
    previous = state["active_stage"]
    same_session = state["stage_session"] is not None and state["stage_session"] == state["session_id"]
    if stage == "4" or not same_session or previous in (None, stage):
        return None
    return {**state, "status": "HANDOFF_REQUIRED"}


def approve(state, finding_ids, report_name, report_ids):
    """(new state, error lines): the approved IDs and READY, valid only under APPROVAL_REQUIRED (R-011, R-009)."""
    if state["status"] != "APPROVAL_REQUIRED":
        return None, [f"PREREQ approve: status is {state['status']}, not APPROVAL_REQUIRED"]
    unknown = [f"PREREQ {finding_id}: not in {report_name}" for finding_id in finding_ids if finding_id not in report_ids]
    if unknown:
        return None, unknown
    return {**state, "approved_ids": list(finding_ids), "status": "READY"}, []


def block(state, finding_id, reason, dirty_paths):
    """(new state, error lines): record a reverted finding as blocked; refused unless approved and the tree is clean (R-004)."""
    if state["active_stage"] not in ("5b", "6b") or finding_id not in state["approved_ids"]:
        return None, [f"PREREQ {finding_id}: not an approved ID of the running batch"]
    if dirty_paths:
        return None, [f"PREFLIGHT {path}: working tree not clean" for path in dirty_paths]
    return {**state, "blocked_ids": {**state["blocked_ids"], finding_id: reason}}, []


def approve_close_out(state):
    """(new state, error lines): close_out and READY from the statuses that DC-01 allows in each stage (R-011)."""
    allowed = CLOSE_OUT_STATUSES.get(state["active_stage"], ())
    if state["status"] not in allowed:
        return None, [f"PREREQ approve --close-out: status {state['status']} in stage {state['active_stage']} cannot close out"]
    return {**state, "close_out": True, "status": "READY"}, []


def finish_close_out(state):
    """A close-out commit landed: back to IDLE with the batch cleared (R-011)."""
    return {**state, "status": "IDLE", "close_out": False, "approved_ids": []}
