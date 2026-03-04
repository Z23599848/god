from typing import Any, Dict
from core.base import AgentState, Subsystem


class TrustModel(Subsystem):
    """
    Maintains a trust score for the user based on the valence of interactions.
    Trust influences how much the agent relies on user input versus exploring independently.
    """

    def __init__(self, name: str = "Trust Model"):
        super().__init__(name)
        self.trust_level: float = 0.5  # 0 (distrust) to 1 (complete trust)
        self.alpha: float = 0.1        # Learning rate for trust

    async def process(self, state: AgentState) -> Dict[str, Any]:
        nlu = state.nlu_result or {}
        sentiment = nlu.get("sentiment", 0.0)
        
        # Determine interaction quality
        interaction_quality = 0.5  # Neutral baseline
        if sentiment > 0.3:
            interaction_quality = 0.8  # Positive interactions slowly build trust
        elif sentiment < -0.3:
            interaction_quality = 0.2  # Negative interactions erode trust
            
        # Update trust using exponential moving average
        self.trust_level += self.alpha * (interaction_quality - self.trust_level)
        self.trust_level = max(0.0, min(1.0, self.trust_level))
        
        # Map to descriptive label
        if self.trust_level > 0.7:
            label = "high"
        elif self.trust_level < 0.3:
            label = "low"
        else:
            label = "moderate"

        return {
            "trust_metric": {
                "level": round(self.trust_level, 3),
                "label": label
            }
        }
