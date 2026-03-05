from typing import Any, Dict, List
from core.base import AgentState, Subsystem

class SelfCorrection(Subsystem):
    """
    Phase 15: Autonomous Self-Evolution.
    Audits recent action results for logical errors or 'silent' failures.
    Suggests concrete self-correction steps to the ActionPlanner.
    """
    def __init__(self, name: str = "Self-Correction Auditor"):
        super().__init__(name)

    async def process(self, state: AgentState) -> Dict[str, Any]:
        results = state.action_results or []
        last_outcome = state.last_outcome or {}
        
        # 1. Analyze for common 'silent' failures or logical inconsistencies
        # e.g. "Command succeeded but output is empty" or "Browser navigated but title is error"
        correction_needed = False
        suggestions = []
        
        for res in results:
            detail = res.get("result", {}).get("detail", "").lower()
            content = res.get("result", {}).get("content", "")
            
            # Pattern: Silent Browser Failure (Empty content on 200 OK)
            if "navigated" in detail and not content:
                correction_needed = True
                suggestions.append("The page content is empty. Try using 'get_elements' or a different URL.")
            
            # Pattern: Silent Terminal Failure or Syntax Error
            if "terminal" in res.get("tool", ""):
                 # If the goal involved 'compress' or 'audit' but output is empty/zero OR contains common error strings
                 error_keywords = ["must precede", "invalid option", "not found", "permission denied", "syntax error"]
                 if not detail or detail == "0" or any(kw in detail.lower() for kw in error_keywords):
                     correction_needed = True
                     suggestions.append(f"Terminal error or zero-effect detected: '{detail}'. Re-generate the command with correct bash syntax.")


        if correction_needed:

            return {
                "self_correction": {
                    "is_needed": True,
                    "suggestions": suggestions,
                    "confidence": 0.9
                }
            }
        
        return {"self_correction": {"is_needed": False}}
