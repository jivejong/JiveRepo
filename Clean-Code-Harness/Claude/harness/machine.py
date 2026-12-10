SLICES_PER_SESSION = 3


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


def after_check(state, violations, unit_done, next_unit, head):
    """New state, DC-01 exit code, and (target, result, detail) status.log events for a check of an armed stage."""
    state = {**state, "stage_session": state["session_id"]}
    if violations:
        return state, 1, []
    if state["status"] != "READY" or state["active_stage"] != "4" or not unit_done:
        return state, 0, []
    finished = state["target_id"]
    slices = state["slices_in_session"] + 1
    state = {**state, "slices_in_session": slices, "target_id": next_unit}
    events = [(finished, "SLICE_DONE", f"head={head}")]
    if slices < SLICES_PER_SESSION:
        return state, 0, events
    events.append((finished, "HANDOFF", f"{SLICES_PER_SESSION} slices in session"))
    return {**state, "status": "HANDOFF_REQUIRED"}, 2, events


def new_session(state):
    """Clear a HANDOFF_REQUIRED lock and the session's slice counter (R-004)."""
    status = state["status"]
    if status == "HANDOFF_REQUIRED":
        status = "READY" if state["active_stage"] else "IDLE"
    return {**state, "status": status, "slices_in_session": 0, "stage_session": None}
