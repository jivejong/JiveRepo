SLICES_PER_SESSION = 3
MAX_STRIKES = 3


def arm(state, stage, target_id):
    return {
        **state,
        "status": "READY",
        "active_stage": stage,
        "target_id": target_id,
        "stage_session": state["session_id"],
        "consecutive_failures": 0,
        "tree_fingerprint": None,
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


def after_check(state, violations, unit_done, next_unit, head, fingerprint):
    """New state, DC-01 exit code, (target, result, detail) status.log events, and whether a strike was added."""
    state = {**state, "stage_session": state["session_id"]}
    if state["status"] != "READY":
        return state, 1 if violations else 0, [], False
    if violations:
        return record_failure(state, violations[0], fingerprint)
    state = {**state, "consecutive_failures": 0, "tree_fingerprint": fingerprint}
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
