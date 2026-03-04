from typing import Any, Dict
from core.base import AgentState, Subsystem


class EmotionRegulation(Subsystem):
    """
    Applies regulation strategies to keep the agent's affect within a
    functional window. Strategies mirror human cognitive reappraisal,
    expressive suppression, and behavioural activation.
    """

    def __init__(self, name: str = "Emotion Regulation"):
        super().__init__(name)
        # Target functional window
        self.valence_floor = -0.5
        self.arousal_ceil = 0.85

    async def process(self, state: AgentState) -> Dict[str, Any]:
        emotional_state = state.emotional_state or {}
        valence = emotional_state.get("valence", 0.0)
        arousal = emotional_state.get("arousal", 0.5)
        label = emotional_state.get("label", "neutral")

        strategy = "none"
        regulated = dict(emotional_state)

        # 1. Reappraisal — very negative valence
        if valence < self.valence_floor:
            regulated["valence"] = valence + 0.15
            strategy = "cognitive_reappraisal"

        # 2. Calm down — very high arousal (anxiety / panic)
        if arousal > self.arousal_ceil:
            regulated["arousal"] = arousal - 0.15
            strategy = "arousal_dampening"

        # 3. Behavioural activation — when sad (low valence, low arousal)
        if label == "sad":
            strategy = "behavioural_activation"
            # Signal that exploration should be prioritised to lift mood
            regulated["activation_needed"] = True

        regulated["regulation_strategy"] = strategy
        return {"emotional_state": regulated}
