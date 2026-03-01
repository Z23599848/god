from typing import Any, Dict
from core.base import AgentState, Subsystem

class MultiModalIntegration(Subsystem):
    """
    Integrates abstracted features from different sensory modalities 
    (vision/browser, text/terminal, internal/body) into a cohesive perceptual gestalt.
    """
    
    def __init__(self, name: str = "Multi-Modal Integration"):
        super().__init__(name)
        
    async def process(self, state: AgentState) -> Dict[str, Any]:
        """Combine specific features into a unified perceptual state."""
        
        # This subsystem relies on the output of SensoryAbstractionLayer
        features = getattr(state, "abstracted_sensory_features", {}) if isinstance(state, AgentState) else state.get("abstracted_sensory_features", {})
        
        # Build the unified gestalt
        gestalt = {
            "primary_focus": "none",
            "context": "unknown",
            "urgency": 0.0,
            "integrated_summary": ""
        }
        
        if features:
            if features.get("source") == "browser":
                gestalt["primary_focus"] = "reading_web"
                gestalt["context"] = features.get("text_summary", "")
                
            if features.get("body_status") == "tired":
                gestalt["urgency"] += 0.5
                gestalt["integrated_summary"] = "I am tired and reading: " + gestalt["context"]
            else:
                gestalt["integrated_summary"] = "I am observing: " + gestalt["context"]
                
        return {"perceptual_gestalt": gestalt}
