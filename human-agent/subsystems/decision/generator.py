import os
from pathlib import Path
from typing import Any, Dict, List, Optional
from core.base import AgentState, Subsystem

DEFAULT_SKILLS_DIR = Path(__file__).resolve().parents[3] / "skills"

# Available action types and their descriptions
ACTION_CATALOGUE = {
    "explore": "Navigate to a URL or explore external information source.",
    "learn": "Summarize and internalize a piece of information.",
    "rest": "Pause and restore energy.",
    "reflect": "Meta-cognitively evaluate recent behaviour.",
    "plan": "Formulate a multi-step plan toward a goal.",
    "communicate": "Compose and send a message or report.",
    "terminal": "Execute a shell command for direct system access.",
    "research": "Use terminal tools (like curl) to gather information.",
    "screenshot": "Take a visual snapshot of the current page.",
    "click": "Interact with a specific element on the page.",
    "type": "Enter text into an input field.",
    "get_elements": "Extract interactive DOM elements from the current page.",
    "learn_doc": "Synthesize a reusable skill from technical documentation or help output.",
    "write_code": "Modify internal subsystem source code for optimization or bug fixing.",
}




class OptionGenerator(Subsystem):
    """
    Generates a list of candidate actions (options) available to the agent
    given its current goals, drives, attention focus, and available tools.
    """

    def __init__(self, name: str = "Option Generator", skills_dir: Optional[Path | str] = None):
        super().__init__(name)
        self.skills_dir = str(Path(skills_dir) if skills_dir is not None else DEFAULT_SKILLS_DIR)

    async def process(self, state: AgentState) -> Dict[str, Any]:
        """Return a ranked list of candidate action dicts."""
        drives = state.drives or {}
        goals = state.goals or []
        heuristics = state.unconscious_heuristics or []
        attention = state.attention_focus or {}

        options: List[Dict[str, Any]] = []

        # 1. Reflex actions from System 1 always surface first
        for h in heuristics:
            if "EMERGENCY_REST" in h:
                options.append({"type": "rest", "target": None, "source": "reflex", "priority": 1.0})
            elif "AUTO_EXPLORE_LINK" in h:
                context = (state.perceptual_gestalt or {}).get("context", "")
                # pull first http URL found in context
                import re
                urls = re.findall(r"https?://\S+", context)
                target = urls[0] if urls else "https://www.google.com"
                options.append({"type": "explore", "target": target, "source": "reflex", "priority": 0.85})

        # 1b. Social/Collaborative overrides
        stance = getattr(state, "social_stance", {}) or {}
        nlu = getattr(state, "nlu_result", {}) or {}
        if stance.get("mode") in ("obedient", "receptive", "cooperative") and nlu.get("intent") in ("question", "command"):
            # Try to find a research target in entities, else use raw excerpt or default
            entities = nlu.get("entities", [])
            raw = nlu.get("raw_excerpt", "").lower()
            
            # Specific trigger for terminal/research if shell/benchmark keywords present
            if any(kw in raw for kw in ["curl", "ls ", "grep", "cat ", "mkdir", "rm ", "chmod", "audit", "compress", "find"]):
                 options.append({
                    "type": "research", 
                    "target": nlu.get("raw_excerpt", ""), 
                    "source": "social", 
                    "priority": 1.0
                })
            else:
                raw_full = state.sensory_input.get("text", "") if state.sensory_input else nlu.get("raw_excerpt", "")
                
                # Filter out generic question words from entities
                clean_entities = [e for e in entities if e.lower() not in ["what", "how", "why", "when", "where", "is", "are"]]
                
                if clean_entities:
                    target = clean_entities[0]
                else:
                    # If it's a question/command, just use the full relevant text
                    target = raw_full
                
                # If command is 'find' or 'research', use the 'research' action (multi-step)

                action_type = "research" if any(kw in raw for kw in ["find", "research", "search"]) else "learn"
                
                options.append({
                    "type": action_type, 
                    "target": target, 
                    "source": "social", 
                    "priority": 1.0
                })






        # 2. Goal-driven options (Multi-Objective Phase 17)
        skill_files = (
            [f for f in os.listdir(self.skills_dir) if f.endswith(".json")]
            if os.path.exists(self.skills_dir)
            else []
        )
        for goal in goals:
            gtype = goal.get("type", "explore")
            if gtype in ACTION_CATALOGUE or any(gtype in f for f in skill_files):
                priority = goal.get("priority", 0.5)
                # Energy scaling: if energy is low, scale down non-essential, non-rest goal priorities
                if state.energy < 0.3 and gtype != "rest" and not goal.get("essential", False):
                    priority *= 0.5
                
                # Check for existing option to avoid duplicates, instead boost priority
                existing = next((o for o in options if o["type"] == gtype and o["target"] == goal.get("target")), None)
                if existing:
                    existing["priority"] = min(1.0, existing["priority"] + 0.2)
                    existing["source"] = "synergy"
                else:
                    options.append({
                        "type": gtype,
                        "target": goal.get("target"),
                        "source": "goal",
                        "priority": priority
                    })

        # 3. Drive-driven options (if nothing urgent from above)
        if not options:
            top_drive = max(drives.items(), key=lambda x: x[1]) if drives else ("curiosity", 0.5)
            drive_name, drive_val = top_drive
            if drive_name == "survival":
                options.append({"type": "rest", "target": None, "source": "drive", "priority": drive_val})
            elif drive_name == "curiosity":
                options.append({
                    "type": "explore",
                    "target": "https://en.wikipedia.org/wiki/Special:Random",
                    "source": "drive",
                    "priority": drive_val * 0.3  # Lower curiosity priority
                })
            else:
                options.append({"type": "reflect", "target": None, "source": "drive", "priority": 0.4})


        # Sort by priority descending
        options.sort(key=lambda o: o["priority"], reverse=True)

        # 4. Antigravity Interactive Options (Phase 13.2)
        # If we have a live page and DOM elements, offer direct interaction
        if state.dom_elements:
            for el in state.dom_elements[:5]: # Top 5 elements
                label = el.get("text", "") or el.get("tag", "")
                if el.get("tag") in ["BUTTON", "A"]:
                    options.insert(0, {
                        "type": "click", 
                        "target": el.get("selector") or f"text={label}", 
                        "source": "antigravity", 
                        "priority": 0.95
                    })
                elif el.get("tag") == "INPUT":
                    options.insert(0, {
                        "type": "type",
                        "target": {"selector": el.get("selector"), "text": "value"},
                        "source": "antigravity",
                        "priority": 0.9
                    })

        # Suggest screenshot if we have a page but no vision yet
        if state.browser_state and not state.last_screenshot:
             options.insert(0, {"type": "screenshot", "target": "page.png", "source": "vision", "priority": 0.8})

        # 🎓 AUTONOMOUS SKILL SUGGESTION (Phase 16)
        text_input = state.sensory_input.get("text", "") if state.sensory_input else ""
        if any(kw in text_input for kw in ["Usage:", "Options:", "SYNOPSIS", "DESCRIPTION", "--help", "man page"]):
            options.insert(0, {
                "type": "learn_doc",
                "target": text_input,
                "source": "skill_synthesis",
                "priority": 0.9
            })

        # Check for learned skills
        if os.path.exists(self.skills_dir):
            for skill_file in skill_files:
                skill_name = skill_file[:-5]
                # If skill name matches keywords in goal or NLU, boost it
                boost = 0.0
                if any(kw in str(goals).lower() for kw in skill_name.split("_")):
                    options.append({
                        "type": skill_name,
                        "target": state.best_option.get("target") if state.best_option else None,
                        "source": "learned_skill",
                        "priority": 0.3 + boost
                    })

        # 🔧 RECURSIVE SELF-MODIFICATION (Phase 18)
        thought = (state.conscious_thoughts or "").lower()
        if any(kw in thought for kw in ["found a bug", "optimization", "bottleneck", "flaw in my source", "rewrite subsystem"]):
            import re
            # Extract potential path from reasoning if mentioned
            path_match = re.search(r"(?:(?:human-agent/)?subsystems/[\w/]+\.py)", thought)
            target_path = path_match.group(0) if path_match else "human-agent/subsystems/action/executor.py"
            options.insert(0, {
                "type": "write_code",
                "target": {"path": target_path, "content": "NEW_CODE_HERE"},
                "source": "recursive_update",
                "priority": 0.95
            })

        return {"candidate_options": options}

