from pathlib import Path
import sys

from streamlit.testing.v1 import AppTest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from catalog import load_fallback_batch


def _app_with_scripted_arcade() -> None:
    # The arcade runs in the browser, so its events are scripted: clear Tier 1, fail Tier 2.
    import app

    outcomes = {1: "tier_cleared", 2: "game_over"}
    app._arcade_component = lambda **args: {
        "event": "round_complete",
        "batch_id": args["batch_id"],
        "outcome": outcomes[args["tier"]],
        "cards": [{"language": "Python", "is_correct": True}],
        "strikes": [],
        "elapsed_ms": 30000,
    }
    app.main()


def test_r010_award_quotes_the_roast_of_the_awarded_tier() -> None:
    screen = AppTest.from_function(_app_with_scripted_arcade, default_timeout=30)
    screen.session_state["demo_only"] = True  # never calls the LLM, whatever the secrets hold
    screen.run()
    screen.button[0].click().run()
    next(button for button in screen.button if button.label == "Start Tier 2").click().run()

    award = next(box.value for box in screen.success if box.value.startswith("Presenter Award"))
    assert "Gavin Belson" in award
    assert load_fallback_batch(1, "Python")["presenter_roast"] in award
