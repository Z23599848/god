from typing import Any, Dict
from core.base import AgentState, Subsystem

class SensoryAbstractionLayer(Subsystem):
    """
    Abstracts raw sensory input into higher-level features.
    For Phase 4, this means parsing raw browser HTML or terminal output
    into structured text, entities, and summaries.
    """
    
    def __init__(self, name: str = "Sensory Abstraction"):
        super().__init__(name)
        
    async def process(self, state: AgentState) -> Dict[str, Any]:
        """Process raw sensory input and extract salient features."""
        
        sensory_input = state.sensory_input or {}
        abstracted_features = {}
        
        # 1. Process Browser Input
        if "browser_content" in sensory_input:
            raw_content = sensory_input["browser_content"]
            # A real implementation would run an NLP pass here to extract keywords
            # For now, we do basic cleaning
            clean_content = str(raw_content).strip()
            
            abstracted_features["text_summary"] = clean_content[:200]
            abstracted_features["length"] = len(clean_content)
            abstracted_features["source"] = "browser"
            
        # 2. Process Internal State as Sensory Input (Interoception)
        if hasattr(state, "energy"):
            abstracted_features["body_status"] = "tired" if state.energy < 0.3 else "energized"
            
        return {"abstracted_sensory_features": abstracted_features}
