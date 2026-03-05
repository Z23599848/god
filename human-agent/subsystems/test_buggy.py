from core.base import Subsystem, AgentState
from typing import Dict, Any

class BuggySubsystem(Subsystem):
    def __init__(self, name: str = "Buggy Subsystem"):
        super().__init__(name)
    
    async def process(self, state: AgentState) -> Dict[str, Any]:
        # This subsystem has a logic bug: it divides by zero if arousal is exactly 0.5
        score = 100 / (state.arousal - 0.5) if (state.arousal - 0.5) != 0 else 0 
        return {"buggy_score": score}
