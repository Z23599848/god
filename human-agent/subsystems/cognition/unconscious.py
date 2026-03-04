from typing import Any, Dict, List
from core.base import AgentState, Subsystem

class UnconsciousProcessing(Subsystem):
    """
    Unconscious processing for System 1.
    Handles fast heuristics, pattern matching, and reflex patterns.
    """
    def __init__(self, name: str = "Unconscious Processing"):
        super().__init__(name)
        
    async def process(self, state: AgentState) -> Dict[str, Any]:
        """Generate fast heuristics and reflex suggestions."""
        drives = state.drives or {}
        gestalt = state.perceptual_gestalt or {}
        
        heuristics = []
        
        # Reflex: If energy < 0.2, immediately suggest rest
        if state.energy < 0.2:
            heuristics.append("Reflex: EMERGENCY_REST")
            
        # Pattern match: If seeing a URL, suggest exploring
        if "http" in gestalt.get("context", ""):
            heuristics.append("Heuristic: AUTO_EXPLORE_LINK")
            
        return {"unconscious_heuristics": heuristics}
