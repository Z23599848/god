from typing import Any, Dict
from core.base import AgentState, Subsystem


class ActionFeedback(Subsystem):
    """
    Converts action outcomes into learning signals:
    - Updates capability confidence (up on success, down on failure).
    - Reduces the drive that triggered the action.
    - Flags anomalies for reflection.
    """

    def __init__(self, capabilities=None, base_drives=None, name: str = "Action Feedback"):
        super().__init__(name)
        self.capabilities = capabilities
        self.base_drives = base_drives

    async def process(self, state: AgentState) -> Dict[str, Any]:
        outcome = state.last_outcome or {}
        success = outcome.get("success", False)
        decision = state.best_option or {}
        action_type = decision.get("type", "reflect")

        # 1. Update capability confidence
        skill_map = {
            "explore": "browse_web",
            "learn": "browse_web",
            "reflect": "reflection",
        }
        skill = skill_map.get(action_type)
        if skill and self.capabilities:
            delta = 0.05 if success else -0.08
            self.capabilities.update_confidence(skill, delta)

        # 2. Partially satisfy the triggering drive
        if self.base_drives and action_type in ("rest",):
            self.base_drives.satisfy_drive("survival", 0.5)
        elif self.base_drives and action_type in ("explore", "learn"):
            self.base_drives.satisfy_drive("curiosity", 0.3)

        # 3. Build learning signal
        signal = {
            "action_type": action_type,
            "success": success,
            "details": outcome.get("details", ""),
            "skill_updated": skill,
        }
        return {"learning_signal": signal}
