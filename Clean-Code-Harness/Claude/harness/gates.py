PROTECTED_IN_STAGE_4 = "SPEC.md"


def check(stage, changed_paths):
    """One `RULE subject: message` line per violation."""
    if stage != "4":
        return []
    return [
        f"BOUNDARY {path}: protected in Stage 4"
        for path in changed_paths
        if path == PROTECTED_IN_STAGE_4
    ]
