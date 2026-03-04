from typing import Any, Dict, List
from core.base import AgentState, Subsystem


class ActionPlanner(Subsystem):
    """
    Converts a high-level decision into a concrete, ordered sequence of steps.
    For simple actions (rest, reflect) the plan is a single step.
    For complex actions (explore → extract → summarise) it produces a multi-step plan.
    """

    def __init__(self, name: str = "Action Planner"):
        super().__init__(name)
        # Expansion templates: decision type → list of step dicts
        self._templates: Dict[str, List[Dict[str, Any]]] = {
            "explore": [
                {"step": 1, "tool": "browser", "action": "navigate", "param_key": "target"},
                {"step": 2, "tool": "browser", "action": "get_content", "param_key": None},
                {"step": 3, "tool": "memory", "action": "store_semantic", "param_key": None},
            ],
            "learn": [
                {"step": 1, "tool": "browser", "action": "search", "param_key": "target"},
                {"step": 2, "tool": "browser", "action": "get_content", "param_key": None},
                {"step": 3, "tool": "llm", "action": "summarise", "param_key": None},
                {"step": 4, "tool": "memory", "action": "store_semantic", "param_key": None},
            ],
            "rest": [
                {"step": 1, "tool": "internal", "action": "set_rest_flag", "param_key": None},
            ],
            "reflect": [
                {"step": 1, "tool": "internal", "action": "reflection_pass", "param_key": None},
            ],
            "plan": [
                {"step": 1, "tool": "llm", "action": "generate_plan", "param_key": "target"},
            ],
            "communicate": [
                {"step": 1, "tool": "llm", "action": "compose_message", "param_key": "target"},
            ],
        }

    async def process(self, state: AgentState) -> Dict[str, Any]:
        decision = state.best_option or {"type": "reflect", "target": None}
        action_type = decision.get("type", "reflect")
        target = decision.get("target")

        template = self._templates.get(action_type, self._templates["reflect"])
        plan = []
        for step in template:
            s = dict(step)
            if s["param_key"] is not None:
                s["param"] = target
            else:
                s["param"] = None
            plan.append(s)

        return {"action_plan": plan, "plan_index": 0}
