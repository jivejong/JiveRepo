SPEED_LEVELS = ("Slow", "Medium", "Fast", "Overdrive")

SPEED_CONFIG = {
    "Slow": 36,
    "Medium": 54,
    "Fast": 86,
    "Overdrive": 122,
    "fast_drop_multiplier": 4,
}


def speed_for_cleared(mode: str, cleared_count: int) -> str:
    if mode == "polyglot":
        if cleared_count < 3:
            return "Slow"
        if cleared_count < 6:
            return "Medium"
        return "Fast"
    if mode == "single":
        if cleared_count < 5:
            return "Slow"
        if cleared_count < 10:
            return "Medium"
        if cleared_count < 15:
            return "Fast"
        return "Overdrive"
    raise ValueError(f"mode {mode!r}: expected 'polyglot' or 'single'")


def advance_polyglot_tier(
    current_tier: int,
    tier_cleared_cards: int,
    strikes_count: int,
) -> str:
    if strikes_count >= 3:
        return "game_over"
    if tier_cleared_cards < 9:
        return "active"
    if current_tier >= 5:
        return "victory"
    return "tier_cleared"


def should_accept_refill(request_id: int, last_request_id: int) -> bool:
    return request_id > last_request_id


def highest_speed(first: str, second: str) -> str:
    if SPEED_LEVELS.index(second) > SPEED_LEVELS.index(first):
        return second
    return first


def compute_post_mortem_metrics(cards: list[dict], elapsed_ms: int) -> tuple[float, float]:
    total = len(cards)
    if total == 0:
        return (0.0, 0.0)
    correct = sum(1 for card in cards if card.get("is_correct"))
    accuracy_pct = round((correct / total) * 100, 1)
    elapsed_min = max(elapsed_ms, 1) / 60000.0
    rpm = round(total / elapsed_min, 1)
    return (accuracy_pct, rpm)


def build_post_mortem_rows(strikes: list[dict]) -> list[dict]:
    rows = []
    for strike in strikes:
        rows.append(
            {
                "Language": str(strike.get("language", "")),
                "Code Snippet": str(strike.get("code", "")),
                "Your Decision": str(strike.get("player_decision", "")).upper(),
                "Ground Truth": "VALID" if strike.get("is_valid") else "DEFECTIVE",
                "Defect Category": str(strike.get("defect_category", "none")),
                "Explanation": str(strike.get("explanation", "")),
            }
        )
    return rows
