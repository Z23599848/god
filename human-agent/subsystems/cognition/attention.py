from typing import Any, Dict, List
from core.base import AgentState, Subsystem

class AttentionMechanism(Subsystem):
    """
    Filters perccived information and memories based on current drives and goals.
    This acts as a bottleneck to prevent cognitive overload.
    """
    def __init__(self, name: str = "Attention"):
        super().__init__(name)
        
    async def process(self, state: AgentState) -> Dict[str, Any]:
        """Select relevant information for conscious processing."""
        gestalt = state.perceptual_gestalt or {}
        drives = state.drives or {}
        goals = state.goals or []
        
        # Simple attention logic:
        # 1. Focus on items related to highest drives
        highest_drive = max(drives.items(), key=lambda x: x[1]) if drives else ("none", 0.0)
        
        # 2. Focus on items related to active goals
        focus_entities = []
        if gestalt.get("primary_focus") == "reading_web":
            focus_entities.append("web_content")
            
        # 3. Calculate saliency
        saliency_map = {
            "web_content": 0.8 if highest_drive[0] == "curiosity" else 0.4,
            "internal_state": 0.9 if highest_drive[0] in ["survival", "security"] else 0.3
        }
        
        focused_input = {
            "top_priority": "internal_state" if highest_drive[0] in ["survival", "security"] else "web_content",
            "saliency": saliency_map,
            "relevant_goals": goals[:2]
        }
        
        return {"attention_focus": focused_input}
