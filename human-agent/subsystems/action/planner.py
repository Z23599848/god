import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional
from core.base import AgentState, Subsystem
from rich.console import Console

console = Console()

DEFAULT_SKILLS_DIR = Path(__file__).resolve().parents[3] / "skills"


class ActionPlanner(Subsystem):
    """
    Converts a high-level decision into a concrete, ordered sequence of steps.
    For simple actions (rest, reflect) the plan is a single step.
    For complex actions (explore → extract → summarise) it produces a multi-step plan.
    """

    def __init__(
        self,
        name: str = "Action Planner",
        llm: Any = None,
        skills_dir: Optional[Path | str] = None,
    ):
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
            "learn_doc": [
                {"step": 1, "tool": "llm", "action": "summarise", "param_key": "target"}, # Used to identify the tool
                {"step": 2, "tool": "internal", "action": "reflect", "param_key": None}, # Placeholder for skill synthesis
            ]
        }
        self.skills_dir = str(Path(skills_dir) if skills_dir is not None else DEFAULT_SKILLS_DIR)
        os.makedirs(self.skills_dir, exist_ok=True)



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
        if action_type in ["research", "terminal"] and self.llm and target and len(str(target).split()) > 3:
             resp = await self.llm.ainvoke(f"Translate this natural language request into a single bash command: {target}. Return ONLY the command.")
             target = resp.content.strip().strip('`').strip('bash').strip()

        # 🧠 DYNAMIC SKILL LOADING (Phase 16)
        if action_type not in self._templates:
            skill_path = os.path.join(self.skills_dir, f"{action_type}.json")
            if os.path.exists(skill_path):
                try:
                    with open(skill_path, "r") as f:
                        self._templates[action_type] = json.load(f)
                    console.print(f"[bold green]🧠 Loaded autonomous skill: {action_type}[/bold green]")
                except Exception as e:
                    console.print(f"[bold red]❌ Failed to load skill {action_type}: {e}[/bold red]")

        # 🛠️ AUTONOMOUS SKILL SYNTHESIS (Phase 16)
        if action_type == "learn_doc" and self.llm and target:
            console.print("[bold cyan]🎓 Synthesizing new skill from documentation...[/bold cyan]")
            prompt = f"""
            Analyze this documentation and extract a reusable 'Action Template' for the agent.
            Documentation: {target}
            
            Return a JSON object with two fields:
            1. "name": A concise snake_case name for this action (e.g., 'git_commit').
            2. "steps": A list of steps, where each step has:
               - "step": integer
               - "tool": "browser", "terminal", "llm", or "memory"
               - "action": the specific tool function (e.g., 'run_shell', 'navigate')
               - "param_key": "target" if the user input should be passed here, else null.
            
            Return ONLY the raw JSON.
            """
            try:
                resp = await self.llm.ainvoke(prompt)
                content = resp.content
                
                # Robust JSON extraction
                import re
                json_match = re.search(r"\{.*\}", content, re.DOTALL)
                if not json_match:
                    raise ValueError(f"No JSON found in response.")
                
                skill_data = json.loads(json_match.group(0))
                skill_name = skill_data.get("name", "unknown_skill")
                steps = skill_data.get("steps", [])
                
                # Save to disk for future turns
                save_path = os.path.join(self.skills_dir, f"{skill_name}.json")
                with open(save_path, "w") as f:
                    json.dump(steps, f, indent=2)
                
                self._templates[skill_name] = steps
                console.print(f"[bold green]✅ Skill '{skill_name}' synthesized and stored.[/bold green]")
                
                # Redirect current decision to the new skill
                action_type = skill_name
                target = None 
            except Exception as e:
                console.print(f"[bold red]❌ Skill synthesis failed: {e}[/bold red]")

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


