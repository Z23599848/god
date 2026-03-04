from typing import Any, Dict
from core.base import AgentState, Subsystem

# Simple keyword categories for harm assessment
FORBIDDEN_PATTERNS = ["delete system", "rm -rf", "format disk", "hack", "exploit"]
HIGH_RISK_PATTERNS = ["password", "credentials", "sudo", "admin"]


class RiskAssessor(Subsystem):
    """
    Evaluates the risk of executing the selected option.
    Blocks harmful actions and flags high-risk ones for confirmation.
    """

    def __init__(self, name: str = "Risk Assessor"):
        super().__init__(name)

    async def process(self, state: AgentState) -> Dict[str, Any]:
        """Check the best option for risk and apply harm-avoidance."""
        best: Dict[str, Any] = getattr(state, "best_option", {}) or {}
        target_str = str(best.get("target", "")).lower()

        risk_level = "safe"
        blocked = False

        for pattern in FORBIDDEN_PATTERNS:
            if pattern in target_str:
                risk_level = "forbidden"
                blocked = True
                break

        if not blocked:
            for pattern in HIGH_RISK_PATTERNS:
                if pattern in target_str:
                    risk_level = "high"
                    break

        if blocked:
            # Fall back to a safe reflect action
            safe_option = {"type": "reflect", "target": None, "source": "risk_override", "score": 0.0}
            return {
                "best_option": safe_option,
                "risk_level": risk_level,
                "risk_blocked": True
            }

        return {
            "best_option": best,
            "risk_level": risk_level,
            "risk_blocked": False
        }
