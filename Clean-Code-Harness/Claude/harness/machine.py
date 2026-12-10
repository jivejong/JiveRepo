def arm(state, stage):
    return {
        **state,
        "status": "READY",
        "active_stage": stage,
        "stage_session": state["session_id"],
        "consecutive_failures": 0,
        "tree_fingerprint": None,
    }


def after_check(state, violations):
    """New state and DC-01 exit code for a check of an armed stage."""
    exit_code = 1 if violations else 0
    return {**state, "stage_session": state["session_id"]}, exit_code
