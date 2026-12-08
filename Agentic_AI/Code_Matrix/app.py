import os
from pathlib import Path
import sys

import streamlit as st
import streamlit.components.v1 as components

sys.path.insert(0, str(Path(__file__).parent))

from badges import build_badge_payload
from catalog import (
    TIER_CATALOG,
    RunConfig,
    find_language_tier,
    get_all_languages,
    get_tier_info,
)
from llm_client import (
    DEFAULT_MAX_BATCHES_PER_SESSION,
    DEFAULT_MODEL,
    generate_batch,
    is_access_granted,
    resolve_live_api_key,
)
from progression import (
    SPEED_CONFIG,
    build_post_mortem_rows,
    compute_post_mortem_metrics,
    highest_speed,
    should_accept_refill,
)

_arcade_component = components.declare_component(
    "arcade_component",
    path=str(Path(__file__).parent / "arcade_component"),
)
_badge_component = components.declare_component(
    "badge_component",
    path=str(Path(__file__).parent / "badge_component"),
)


def init_session_state() -> None:
    defaults = {
        "screen": "start",
        "run_config": None,
        "batch_id": 0,
        "current_tier": 1,
        "current_batch": None,
        "next_batch": None,
        "last_refill_request_id": 0,
        "all_cards": [],
        "all_strikes": [],
        "total_elapsed_ms": 0,
        "strikes_count": 0,
        "highest_tier_cleared": 0,
        "peak_speed": "Slow",
        "last_roast": "",
        "access_code": None,
        "demo_only": False,
        "fallback_reason": None,
        "run_outcome": None,
        "telemetry": {
            "llm_tokens": 0,
            "estimated_cost_usd": 0.0,
            "batches_generated": 0,
            "fallback_mode": True,
        },
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _read_secret(key: str, default: str | None = None) -> str | None:
    env_val = os.environ.get(key, default)
    try:
        val = st.secrets.get(key, env_val)
    except Exception:
        val = env_val
    if val is None:
        return None
    text = str(val).strip()
    return text or None


def get_runtime_secrets() -> dict:
    raw_cap = _read_secret("MAX_BATCHES_PER_SESSION")
    try:
        max_batches = int(raw_cap) if raw_cap is not None else DEFAULT_MAX_BATCHES_PER_SESSION
    except ValueError:
        max_batches = DEFAULT_MAX_BATCHES_PER_SESSION
    return {
        "api_key": _read_secret("GEMINI_API_KEY"),
        "model": _read_secret("GEMINI_MODEL", DEFAULT_MODEL) or DEFAULT_MODEL,
        "access_code": _read_secret("ACCESS_CODE"),
        "max_batches_per_session": max(0, max_batches),
    }


def fetch_session_batch(tier: int, language: str, mode: str, cycle_offset: int = 0) -> dict:
    secrets = get_runtime_secrets()
    tel = st.session_state.telemetry
    effective_key, gate_reason = resolve_live_api_key(
        secrets["api_key"],
        configured_code=secrets["access_code"],
        provided_code=st.session_state.access_code,
        demo_only=st.session_state.demo_only,
        batches_generated=tel["batches_generated"],
        max_batches=secrets["max_batches_per_session"],
    )
    presenter = get_tier_info(tier).presenter if mode == "polyglot" else None
    batch, delta = generate_batch(
        language, tier, presenter, effective_key, model=secrets["model"], cycle_offset=cycle_offset
    )
    tel["llm_tokens"] += delta.llm_tokens
    tel["estimated_cost_usd"] = round(tel["estimated_cost_usd"] + delta.estimated_cost_usd, 6)
    tel["batches_generated"] += delta.batches_generated
    tel["fallback_mode"] = delta.fallback_mode
    st.session_state.fallback_reason = gate_reason or delta.fallback_reason
    return {
        "snippets": [item.model_dump() for item in batch.snippets],
        "presenter_roast": batch.presenter_roast,
    }


def start_tier_round(tier: int, language: str) -> None:
    cfg: RunConfig = st.session_state.run_config
    with st.spinner(f"[CRT://COMPILER] Synthesizing Tier {tier} {language} triage batch..."):
        batch = fetch_session_batch(tier, language, cfg.mode)
    st.session_state.run_config = RunConfig(
        mode=cfg.mode, selected_language=language, access_code=cfg.access_code
    )
    st.session_state.current_tier = tier
    st.session_state.current_batch = batch
    st.session_state.next_batch = None
    st.session_state.last_refill_request_id = 0
    st.session_state.batch_id += 1
    st.session_state.screen = "playing"
    st.rerun()


def start_new_run(mode: str, selected_language: str) -> None:
    tier = 1 if mode == "polyglot" else find_language_tier(selected_language)
    st.session_state.run_config = RunConfig(
        mode=mode,
        selected_language=selected_language,
        access_code=st.session_state.access_code,
    )
    st.session_state.all_cards = []
    st.session_state.all_strikes = []
    st.session_state.total_elapsed_ms = 0
    st.session_state.strikes_count = 0
    st.session_state.highest_tier_cleared = 0
    st.session_state.peak_speed = "Slow"
    st.session_state.last_roast = ""
    st.session_state.run_outcome = None
    start_tier_round(tier, selected_language)


def build_run_outcome(outcome_name: str, cfg: RunConfig) -> dict:
    cards = st.session_state.all_cards
    accuracy, rpm = compute_post_mortem_metrics(cards, st.session_state.total_elapsed_ms)
    audited = list(dict.fromkeys(c.get("language", cfg.selected_language) for c in cards))
    cleared_tier = st.session_state.highest_tier_cleared
    presenter = get_tier_info(max(1, cleared_tier)).presenter if cfg.mode == "polyglot" else None
    roast = st.session_state.last_roast or st.session_state.current_batch.get("presenter_roast", "")
    return {
        "mode": cfg.mode,
        "selected_language": cfg.selected_language,
        "outcome": outcome_name,
        "highest_tier_cleared": cleared_tier,
        "peak_speed": st.session_state.peak_speed,
        "audited_languages": audited or [cfg.selected_language],
        "accuracy_pct": accuracy,
        "rpm": rpm,
        "presenter_name": presenter,
        "presenter_roast": roast,
        "strikes": st.session_state.all_strikes,
    }


def handle_round_complete(event: dict, cfg: RunConfig, tier: int) -> None:
    st.session_state.all_cards.extend(event.get("cards", []))
    st.session_state.all_strikes.extend(event.get("strikes", []))
    st.session_state.total_elapsed_ms += int(event.get("elapsed_ms", 0))
    st.session_state.strikes_count = int(event.get("strikes_count", st.session_state.strikes_count))
    st.session_state.peak_speed = highest_speed(
        st.session_state.peak_speed, event.get("peak_speed", "Slow")
    )
    st.session_state.last_roast = st.session_state.current_batch.get("presenter_roast", "")

    outcome_name = event.get("outcome", "game_over")
    if outcome_name == "tier_cleared":
        st.session_state.highest_tier_cleared = tier
        st.session_state.current_tier = tier + 1
        st.session_state.screen = "tier_briefing"
        st.rerun()

    if outcome_name == "victory":
        st.session_state.highest_tier_cleared = 5
    st.session_state.run_outcome = build_run_outcome(outcome_name, cfg)
    st.session_state.screen = "summary"
    st.rerun()


def render_start_screen() -> None:
    st.subheader("Select Mode")
    mode_label = st.radio(
        "Game Mode",
        ["Polyglot Master Mode", "Single Language Mode"],
        horizontal=True,
    )
    mode = "polyglot" if mode_label == "Polyglot Master Mode" else "single"
    if mode == "polyglot":
        selected_language = st.selectbox(
            "Tier 1 Language (Modern Contemporary)",
            list(get_tier_info(1).languages),
        )
    else:
        selected_language = st.selectbox(
            "Select Any Language (Tiers 1-5)",
            get_all_languages(),
        )

    with st.expander("View 5-Tier Language Roster"):
        for tier_num, info in TIER_CATALOG.items():
            st.write(f"Tier {tier_num} — {info.name}: {', '.join(info.languages)}")

    if st.button("Start Run", type="primary"):
        start_new_run(mode, selected_language)


def render_tier_briefing_screen() -> None:
    tier = st.session_state.current_tier
    info = get_tier_info(tier)
    lives = max(0, 3 - st.session_state.strikes_count)
    st.subheader(f"Tier {tier} Briefing — {info.name}")
    st.info(f"Presenter: {info.presenter} ({info.title}) | Lives Remaining: {lives}/3")
    if st.session_state.last_roast:
        st.caption(f"Last Tier Roast: \"{st.session_state.last_roast}\"")
    selected_language = st.selectbox(
        f"Select Tier {tier} Language",
        list(info.languages),
    )
    if st.button(f"Start Tier {tier}", type="primary"):
        start_tier_round(tier, selected_language)


def render_access_gate_screen(configured_code: str) -> None:
    st.subheader("Access Gate")
    st.caption("Enter an access code for live LLM snippet generation, or play offline demo mode.")
    code_input = st.text_input("Access Code", type="password")
    col_unlock, col_demo = st.columns(2)
    if col_unlock.button("Unlock Live Mode", type="primary"):
        if is_access_granted(configured_code, code_input):
            st.session_state.access_code = code_input.strip()
            st.session_state.demo_only = False
            st.rerun()
        st.error("Invalid access code.")
    if col_demo.button("Play Offline Demo"):
        st.session_state.demo_only = True
        st.session_state.fallback_reason = "demo_mode"
        st.rerun()


def render_playing_screen() -> None:
    cfg: RunConfig = st.session_state.run_config
    batch = st.session_state.current_batch
    tier = st.session_state.current_tier
    tel = st.session_state.telemetry
    reason = st.session_state.fallback_reason
    if tel["fallback_mode"]:
        label = {
            "batch_cap_reached": "Fallback Mode (Session batch cap reached)",
            "demo_mode": "Offline Demo Mode",
            "access_gate_locked": "Fallback Mode (Access gate locked)",
        }.get(reason, "Fallback / Demo Mode active")
        st.info(
            f"{label} — {tel['llm_tokens']} tokens | "
            f"${tel['estimated_cost_usd']:.4f} | {tel['batches_generated']} live batches"
        )
    else:
        st.success(
            f"Live Gemini Batch Mode — {tel['llm_tokens']} tokens | "
            f"${tel['estimated_cost_usd']:.4f} | {tel['batches_generated']} batches"
        )
    st.caption("Controls: Left / A = REJECT/BUG | Right / D = LGTM/PROD | Down / S = Fast-Drop | Drag or Touch Swipe (>40px)")

    event = _arcade_component(
        mode=cfg.mode,
        tier=tier,
        language=cfg.selected_language,
        snippets=batch["snippets"],
        batch_id=st.session_state.batch_id,
        speed_config=SPEED_CONFIG,
        initial_strikes_count=st.session_state.strikes_count,
        next_batch=st.session_state.next_batch,
        key="code_matrix_arcade",
    )

    if not isinstance(event, dict) or event.get("batch_id") != st.session_state.batch_id:
        return
    if event.get("event") == "need_batch":
        req_id = int(event.get("request_id", 0))
        if should_accept_refill(req_id, st.session_state.last_refill_request_id):
            refill = fetch_session_batch(tier, cfg.selected_language, cfg.mode, cycle_offset=req_id)
            st.session_state.last_refill_request_id = req_id
            st.session_state.next_batch = {"batch_id": req_id, "snippets": refill["snippets"]}
            st.rerun()
    elif event.get("event") == "round_complete":
        handle_round_complete(event, cfg, tier)


def inject_crt_theme() -> None:
    st.markdown(
        """
        <style>
        html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
            background-color: #000000 !important;
            color: #33ff33 !important;
            font-family: 'Courier New', Courier, monospace !important;
        }
        .stApp::after {
            content: "";
            position: fixed;
            inset: 0;
            pointer-events: none;
            z-index: 9999;
            background: repeating-linear-gradient(
                to bottom,
                rgba(51, 255, 51, 0.04) 0px,
                rgba(51, 255, 51, 0.04) 1px,
                transparent 1px,
                transparent 3px
            );
        }
        .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label,
        .stApp span:not([data-testid="stIconMaterial"]),
        [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {
            color: #33ff33 !important;
            font-family: 'Courier New', Courier, monospace !important;
        }
        [data-testid="stIconMaterial"] {
            color: #33ff33 !important;
        }
        .stButton > button, input, [data-baseweb="select"] > div {
            background-color: #000000 !important;
            color: #33ff33 !important;
            border: 1px solid #33ff33 !important;
        }
        table, th, td {
            background-color: #000000 !important;
            color: #33ff33 !important;
            border-color: #1f991f !important;
            font-family: 'Courier New', Courier, monospace !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _render_telemetry_metrics(outcome: dict, tel: dict) -> None:
    rank_label = (
        f"Tier {outcome['highest_tier_cleared']}/5"
        if outcome["mode"] == "polyglot"
        else outcome["peak_speed"]
    )
    rank_title = "Highest Tier" if outcome["mode"] == "polyglot" else "Peak Speed"
    row1 = st.columns(3)
    row1[0].metric("Mode", outcome["mode"].title())
    row1[1].metric(rank_title, rank_label)
    row1[2].metric("Accuracy", f"{outcome['accuracy_pct']}%")
    row2 = st.columns(3)
    row2[0].metric("RPM", f"{outcome['rpm']}")
    row2[1].metric("LLM Tokens", str(tel["llm_tokens"]))
    row2[2].metric("Est. Cost", f"${tel['estimated_cost_usd']:.4f}")


def render_summary_screen() -> None:
    outcome = st.session_state.run_outcome
    tel = st.session_state.telemetry
    badge_payload = build_badge_payload(outcome, tel)
    st.subheader(f"Run Complete: {outcome['outcome'].upper()}")
    _render_telemetry_metrics(outcome, tel)
    if tel["fallback_mode"]:
        st.caption(f"Offline Fallback Bank active ({tel['batches_generated']} live LLM batches)")
    award = badge_payload["presenter_award"]
    if award:
        st.success(f"Presenter Award — {award['presenter_name']} ({award['tier_title']}): \"{award['roast']}\"")
    _badge_component(
        **badge_payload["component_args"],
        key=f"badge_export_{st.session_state.batch_id}",
    )
    st.subheader("Incident Post-Mortem")
    rows = build_post_mortem_rows(outcome["strikes"])
    if rows:
        st.table(rows)
    else:
        st.success("Zero production incidents — clean audit!")
    if st.button("New Run", type="primary"):
        st.session_state.screen = "start"
        st.rerun()


def main() -> None:
    st.set_page_config(page_title="Code_Matrix", layout="centered")
    inject_crt_theme()
    init_session_state()
    st.title("CODE_MATRIX")

    secrets = get_runtime_secrets()
    gate_code = secrets["access_code"]
    if gate_code and not is_access_granted(gate_code, st.session_state.access_code) and not st.session_state.demo_only:
        render_access_gate_screen(gate_code)
        return

    screen = st.session_state.screen
    if screen == "start":
        render_start_screen()
    elif screen == "tier_briefing":
        render_tier_briefing_screen()
    elif screen == "playing":
        render_playing_screen()
    else:
        render_summary_screen()


if __name__ == "__main__":
    main()
