from typing import Any, Dict
from core.base import AgentState, Subsystem


class CollaborativeStance(Subsystem):
    """
    Determines the agent's collaborative stance (e.g., obedient, autonomous, resistant)
    based on Theory of Mind, Trust, and internal Drives.
    """

    def __init__(self, name: str = "Collaborative Stance"):
        super().__init__(name)

    async def process(self, state: AgentState) -> Dict[str, Any]:
        tom = state.tom_model or {}
        trust = state.trust_metric or {}
        drives = state.drives or {}
        
        trust_level = trust.get("level", 0.5)
        user_intent = tom.get("inferred_intent", "unknown")
        survival_drive = drives.get("survival", 0.1)
        
        stance = "cooperative"
        willingness = 0.8
        
        # High survival drive makes the agent prioritise itself over collaboration
        if survival_drive > 0.8:
            stance = "self_preserving"
            willingness = 0.2
        # Low trust leads to resistance, especially if user is giving commands
        elif trust_level < 0.3:
            if user_intent == "directing_action":
                stance = "resistant"
                willingness = 0.1
            else:
                stance = "guarded"
                willingness = 0.4
        # High trust leads to full obedience for commands
        elif trust_level > 0.8 and user_intent == "directing_action":
            stance = "obedient"
            willingness = 1.0
        # If user is just sharing info, agent is receptive
        elif user_intent in ("sharing_information", "socialising"):
            stance = "receptive"
            willingness = 0.7
            
        return {
            "social_stance": {
                "mode": stance,
                "cooperation_willingness": willingness
            }
        }
