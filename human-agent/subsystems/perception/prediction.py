from typing import Any, Dict
from core.base import AgentState, Subsystem

class PredictiveProcessing(Subsystem):
    """
    Generates predictions about sensory input and calculates prediction errors.
    This drives attention and learning (surprise/error minimizes over time).
    """
    
    def __init__(self, name: str = "Predictive Processing"):
        super().__init__(name)
        self.last_predictions = {}
        self.prediction_error = 0.0
        
    async def process(self, state: AgentState) -> Dict[str, Any]:
        """Compare current gestalt to past predictions and generate new predictions."""
        
        gestalt = getattr(state, "perceptual_gestalt", {}) if isinstance(state, AgentState) else state.get("perceptual_gestalt", {})
        current_focus = gestalt.get("primary_focus", "none")
        
        # 1. Calculate prediction error (surprise)
        error = 0.0
        if self.last_predictions:
            expected_focus = self.last_predictions.get("expected_focus")
            if expected_focus and expected_focus != current_focus:
                error = 0.8  # Surprising! Focused on something different than expected
            else:
                error = 0.1  # Expected
                
        self.prediction_error = error
        
        # 2. Generate new predictions for next cycle
        new_predictions = {
            # Predict that whatever we are looking at doesn't suddenly vanish
            "expected_focus": current_focus 
        }
        
        self.last_predictions = new_predictions
        
        return {
            "predictions": [new_predictions],
            "prediction_error": self.prediction_error
        }
