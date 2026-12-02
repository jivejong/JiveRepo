FAKE_WAV = b"RIFFtestWAVE"


class FakeGeminiAdapter:
    def __init__(
        self,
        *,
        seed: dict | None = None,
        starting_heat: int = 5,
        cues: list[str] | None = None,
        spoken_text: str | None = None,
        feedbacks: list[dict] | None = None,
        scores: list[tuple[int, int]] | None = None,
        callouts: dict[int, tuple[str, str]] | None = None,
        summary_override: dict | None = None,
        fail_voice: str | None = None,
    ) -> None:
        self.seed = seed or {"mood": "expectant", "secret_reason": "Quiet week.", "starting_heat": starting_heat}
        self.cues = cues or []
        self.spoken_text = spoken_text
        self.feedbacks = feedbacks or []
        self.scores = scores or []
        self.callouts = callouts or {}
        self.summary_override = summary_override
        self.fail_voice = fail_voice
        self.preacher_calls: list[dict] = []
        self.tts_calls: list[tuple[str, str, str]] = []

    def generate_seed(self, subject: str) -> tuple[dict, int]:
        return self.seed, 10

    def generate_preacher_movement(self, subject, movement, prior_movements, last_feedback, closing_mode):
        self.preacher_calls.append({"movement": movement, "last_feedback": last_feedback, "closing_mode": closing_mode})
        cue = self.cues[movement - 1] if movement - 1 < len(self.cues) else "none"
        text = self.spoken_text or f"Movement {movement} on {subject}."
        return {"vocal_direction": "Warm", "spoken_text": text, "organ_cue": cue}, 20, int(cue != "none")

    def evaluate_movement(self, subject, seed, movement, preacher_movement, current_heat):
        if movement - 1 < len(self.feedbacks):
            fb = self.feedbacks[movement - 1]
            return fb, 15, 2 if fb.get("explicit_call") else 1
        if movement in self.callouts:
            call, voice = self.callouts[movement]
            return {
                "implicit_cues": ["HANDS_RAISED"],
                "explicit_call": call,
                "callout_voice": voice,
                "substance_score": 3,
                "resonance_score": 3,
                "internal_thought": "Moved.",
            }, 15, 2
        substance, resonance = self.scores[movement - 1] if movement - 1 < len(self.scores) else (3, 3)
        return {
            "implicit_cues": ["NODDING_SLOWLY"],
            "substance_score": substance,
            "resonance_score": resonance,
            "internal_thought": "Steady.",
        }, 15, 1

    def generate_closing_summary(self, subject, seed, outcome, turn_scores):
        if self.summary_override is not None:
            return self.summary_override, 10
        return {"summary": f"Concluded with {outcome}."}, 10

    def synthesize_speech(self, text: str, voice: str, vocal_direction: str = "") -> tuple[bytes, int]:
        self.tts_calls.append((text, voice, vocal_direction))
        if self.fail_voice == voice:
            raise RuntimeError("Blocked by safety filter")
        return FAKE_WAV, 40
