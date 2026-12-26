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
            # Base score from priority
            score = opt.get("priority", 0.5)

            # 🎯 MULTI-GOAL ALIGNMENT (Phase 17)
            for goal in state.goals or []:
                # Direct match bonus
                if opt["type"] == goal["type"] and opt["target"] == goal.get("target"):
                    score += 0.3
                # Partial match (type only)
                elif opt["type"] == goal["type"]:
                    score += 0.1

            # 🎭 EMOTIONAL MODULATION (Phase 8/17)
            mood_mods = getattr(state, "mood_drive_mods", {}) or {}
            if opt["type"] in ["explore", "research"]:
                score += mood_mods.get("curiosity", 0)
            elif opt["type"] == "rest":
                score += mood_mods.get("survival", 0)

            # 🔋 ENERGY CONSTRAINTS
            if opt["type"] in ["explore", "research", "learn", "learn_doc"] and energy < 0.3:
                score -= 0.3
            elif opt["type"] == "rest" and energy <= 0.2:
                score += 0.5

            # 🛡️ RISK MODIFIER
            if getattr(state, "risk_level", "safe") == "dangerous" and "terminal" in opt["type"]:
                score -= 0.2

            scored.append({**opt, "score": round(score, 4)})

        best = max(scored, key=lambda o: o["score"])
        return {"best_option": best, "scored_options": scored}
