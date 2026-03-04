from typing import Any, Dict
from core.base import AgentState, Subsystem


class AffectiveState(Subsystem):
    """
    Computes the agent's current affective state using a 2D valence/arousal model
    (Russell's circumplex model of affect).
    
    - Valence  : -1 (negative) to +1 (positive)
    - Arousal  :  0 (calm) to 1 (excited)
    
    Sources of affect:
      - Outcome success/failure  → valence shift
      - Prediction error         → arousal shift
      - Drive satisfaction level → background valence
      - Energy level             → arousal baseline
    """

    def __init__(self, name: str = "Affective State"):
        super().__init__(name)
        self.valence: float = 0.0
        self.arousal: float = 0.5

    async def process(self, state: AgentState) -> Dict[str, Any]:
        outcome = state.last_outcome or {}
        success = outcome.get("success", True)
        pred_error = state.prediction_error or 0.0
        energy = state.energy
        drives = state.drives or {}
        curiosity = drives.get("curiosity", 0.5)
        survival = drives.get("survival", 0.1)

        # --- Valence update ---
        # Success/failure creates an immediate valence shift
        valence_delta = 0.2 if success else -0.2
        # High curiosity being exercised feels good
        valence_delta += curiosity * 0.05
        # High unmet survival drive feels bad
        valence_delta -= survival * 0.1
        # Clamp towards zero (emotions fade)
        self.valence = self.valence * 0.85 + valence_delta
        self.valence = max(-1.0, min(1.0, self.valence))

        # --- Arousal update ---
        # Surprise spikes arousal
        arousal_delta = pred_error * 0.3
        # Low energy lowers arousal
        arousal_delta -= (1.0 - energy) * 0.1
        self.arousal = self.arousal * 0.85 + 0.5 * 0.15 + arousal_delta
        self.arousal = max(0.0, min(1.0, self.arousal))

        # Map to a named emotion for display
        emotion_label = self._label(self.valence, self.arousal)

        emotional_state = {
            "valence": round(self.valence, 3),
            "arousal": round(self.arousal, 3),
            "label": emotion_label,
        }
        return {"emotional_state": emotional_state}

    @staticmethod
    def _label(v: float, a: float) -> str:
        if v > 0.3 and a > 0.6:
            return "excited"
        elif v > 0.3 and a <= 0.6:
            return "content"
        elif v < -0.3 and a > 0.6:
            return "anxious"
        elif v < -0.3 and a <= 0.6:
            return "sad"
        else:
            return "neutral"
