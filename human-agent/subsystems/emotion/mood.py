from typing import Any, Dict
from core.base import AgentState, Subsystem


class MoodModel(Subsystem):
    """
    Tracks sustained mood as a slow-moving average of recent emotional states.
    Mood feeds back into drive levels and decision-making (happy → more curious;
    sad → more survival-focused).
    """

    def __init__(self, name: str = "Mood Model"):
        super().__init__(name)
        self.mood_valence: float = 0.0   # sustained valence
        self.mood_arousal: float = 0.5   # sustained arousal
        self.alpha: float = 0.05         # learning rate (slow-moving)

    async def process(self, state: AgentState) -> Dict[str, Any]:
        emotional_state = state.emotional_state or {}
        instant_v = emotional_state.get("valence", 0.0)
        instant_a = emotional_state.get("arousal", 0.5)

        # Exponential moving average
        self.mood_valence += self.alpha * (instant_v - self.mood_valence)
        self.mood_arousal += self.alpha * (instant_a - self.mood_arousal)

        mood_label = self._label(self.mood_valence, self.mood_arousal)

        # Optional drive modulation based on mood
        drive_mods = {}
        if self.mood_valence > 0.2:
            drive_mods["curiosity"] = 0.05   # Positive mood boosts curiosity
        elif self.mood_valence < -0.2:
            drive_mods["survival"] = 0.05    # Negative mood heightens vigilance

        return {
            "mood": {
                "valence": round(self.mood_valence, 3),
                "arousal": round(self.mood_arousal, 3),
                "label": mood_label,
            },
            "mood_drive_mods": drive_mods,
        }

    @staticmethod
    def _label(v: float, a: float) -> str:
        if v > 0.15:
            return "positive"
        elif v < -0.15:
            return "negative"
        return "neutral"
