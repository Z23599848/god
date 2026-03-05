from typing import Any, Dict, List
from core.base import AgentState, Subsystem
from rich.console import Console

console = Console()


class ActionPlanner(Subsystem):
    """
    Converts a high-level decision into a concrete, ordered sequence of steps.
    For simple actions (rest, reflect) the plan is a single step.
    For complex actions (explore → extract → summarise) it produces a multi-step plan.
    """

    def __init__(self, name: str = "Action Planner", llm: Any = None):
        super().__init__(name)
        self.llm = llm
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
            "research": [
                {"step": 1, "tool": "terminal", "action": "run_shell", "param_key": "target"}, # raw command or curl
                {"step": 2, "tool": "llm", "action": "summarise", "param_key": None},
                {"step": 3, "tool": "memory", "action": "store_semantic", "param_key": None},
            ],
            "terminal": [
                {"step": 1, "tool": "terminal", "action": "run_shell", "param_key": "target"},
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
            "click": [
                {"step": 1, "tool": "browser", "action": "click", "param_key": "target"},
            ],
            "type": [
                {"step": 1, "tool": "browser", "action": "type", "param_key": "target"},
            ],
            "screenshot": [
                {"step": 1, "tool": "browser", "action": "screenshot", "param_key": "target"},
            ],
            "get_elements": [
                {"step": 1, "tool": "browser", "action": "get_elements", "param_key": None},
            ],
        }


    async def process(self, state: AgentState) -> Dict[str, Any]:
        decision = state.best_option or {"type": "reflect", "target": None}
        action_type = decision.get("type", "reflect")
        target = decision.get("target")

        # 🚀 DYNAMIC POLICY SWITCHING (God-Tier Resilience)
        last_outcome = getattr(state, "last_outcome", {}) or {}
        error_class = last_outcome.get("error_class")
        
        # If we were blocked by a WAF in the previous turn and were using the browser, pivot to terminal.
        if error_class == "BLOCKED_BY_WAF" and action_type in ["learn", "explore"]:
            console.print("[bold yellow]🛡️  Bot block detected. Pivoting to terminal strategy (VDT-03 Resilience).[/bold yellow]")
            action_type = "research"
            
            # Smart URL/Search formatting for curl fallback
            if target:
                if "http" in str(target):
                    target = f"curl -s -L -A 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36' '{target}'"
                else:
                    # It's a search query, use DDG Lite
                    query_encoded = str(target).replace(' ', '+')
                    target = f"curl -s -L -A 'Mozilla/5.0' 'https://html.duckduckgo.com/html/?q={query_encoded}'"

        # 🚨 AUTONOMOUS SELF-EVOLUTION (Phase 15 Self-Correction)
        self_corr = getattr(state, "self_correction", {}) or {}
        correction_steps = []
        if self_corr.get("is_needed"):
            suggestions = self_corr.get("suggestions", [])
            for sug in suggestions:
                cmd = sug
                if self.llm and len(str(sug).split()) > 3:
                    resp = await self.llm.ainvoke(f"Translate this natural language fix into a single bash command: {sug}. Return ONLY the command.")
                    cmd = resp.content.strip().strip('`').strip('bash').strip()

                if "terminal" in sug.lower() or "command" in sug.lower():
                    correction_steps.append({"step": 0, "tool": "terminal", "action": "run_shell", "param": cmd})
                elif "page" in sug.lower() or "content" in sug.lower():
                    correction_steps.append({"step": 0, "tool": "browser", "action": "get_elements", "param": None})
                    correction_steps.append({"step": 0, "tool": "browser", "action": "screenshot", "param": "self_fix.png"})

        # Translate natural language target into command if needed
        if action_type in ["research", "terminal"] and self.llm and len(str(target).split()) > 3:
             resp = await self.llm.ainvoke(f"Translate this natural language request into a single bash command: {target}. Return ONLY the command.")
             target = resp.content.strip().strip('`').strip('bash').strip()

        template = self._templates.get(action_type, self._templates["reflect"])
        plan = []
        
        # Add correction steps first
        plan.extend(correction_steps)
        
        for step in template:
            s = dict(step)
            if s["param_key"] is not None:
                s["param"] = target
            else:
                s["param"] = None
            plan.append(s)


        # Re-index
        for i, s in enumerate(plan):
            s["step"] = i + 1

        return {"action_plan": plan, "plan_index": 0}


