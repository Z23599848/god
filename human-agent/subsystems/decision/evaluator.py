from typing import Any, Dict, List
from core.base import AgentState, Subsystem


class OptionEvaluator(Subsystem):
    """
    Scores candidate options against drives, goals, values, and energy.
    Returns the single best option (the 'decision').
    """

    def __init__(self, name: str = "Option Evaluator"):
        super().__init__(name)

    async def process(self, state: AgentState) -> Dict[str, Any]:
        """Score each option and return the best one."""
        options: List[Dict[str, Any]] = getattr(state, "candidate_options", []) or []
        drives = state.drives or {}
        energy = state.energy

        if not options:
            return {
                "best_option": {"type": "reflect", "target": None, "score": 0.0}
            }

        scored = []
        for opt in options:
            score = opt.get("priority", 0.5)

            # Penalise exploration if energy is critically low
            if opt["type"] == "explore" and energy < 0.3:
                score -= 0.4

            # Bonus for rest if survival drive is high
            if opt["type"] == "rest" and drives.get("survival", 0) > 0.7:
                score += 0.3

            # Reflex actions always keep their original priority
            if opt.get("source") == "reflex":
                score = opt["priority"]

            scored.append({**opt, "score": round(score, 4)})

        best = max(scored, key=lambda o: o["score"])
        return {"best_option": best, "scored_options": scored}
