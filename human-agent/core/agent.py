"""
Main human-like agent implementation using LangGraph.
This is the core cognitive loop that coordinates all subsystems.
"""

import os
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from rich.console import Console
from rich.panel import Panel

from core.config import get_config
from core.base import AgentState
from langchain_ollama import ChatOllama
from subsystems.browser import BrowserAgent

# Memory Subsystems
from subsystems.memory.short_term import ShortTermMemory
from subsystems.memory.episodic import EpisodicMemory
from subsystems.memory.semantic import SemanticMemory
from subsystems.memory.procedural import ProceduralMemory
from core.base import Experience, AgentState

# Self-Model & Drive Subsystems
from subsystems.self_model.identity import Identity
from subsystems.self_model.capabilities import Capabilities
from subsystems.self_model.history import AutobiographicalHistory
from subsystems.drives.base_drives import BaseDrives
from subsystems.drives.regulation import HomeostaticRegulation

# Perception Subsystems
from subsystems.perception.sensors import SensoryAbstractionLayer
from subsystems.perception.integration import MultiModalIntegration
from subsystems.perception.world_model import WorldModel
from subsystems.perception.prediction import PredictiveProcessing

# Cognition Subsystems
from subsystems.cognition.attention import AttentionMechanism
from subsystems.cognition.conscious import ConsciousWorkspace
from subsystems.cognition.unconscious import UnconsciousProcessing

# Decision Subsystems
from subsystems.decision.generator import OptionGenerator
from subsystems.decision.evaluator import OptionEvaluator
from subsystems.decision.risk import RiskAssessor

# Action Subsystems
from subsystems.action.planner import ActionPlanner
from subsystems.action.executor import ActionExecutor
from subsystems.action.feedback import ActionFeedback
from subsystems.action.self_check import SelfCorrection


# Emotion Subsystems
from subsystems.emotion.affect import AffectiveState
from subsystems.emotion.regulation import EmotionRegulation
from subsystems.emotion.mood import MoodModel

# Language Subsystems
from subsystems.language.nlu import NaturalLanguageUnderstanding
from subsystems.language.nlg import NaturalLanguageGenerator
from subsystems.language.dialogue import DialogueManager

# Social Cognition Subsystems
from subsystems.social.tom import TheoryOfMind
from subsystems.social.trust import TrustModel
from subsystems.social.collaboration import CollaborativeStance

console = Console()

class HumanAgent:
    """
    Human-like autonomous agent with continuous cognitive processing.
    
    Architecture:
        - Built on LangGraph for durable, stateful execution
        - Parallel subsystems (perception, memory, drives, emotion, etc.)
        - Continuous loop with rest/consolidation cycles
    """
    
    def __init__(self):
        self.config = get_config()
        self.graph = self._build_graph()
        self.checkpointer = MemorySaver()
        self.compiled_graph = None
        
        # Initialize Subsystems
        self.llm = ChatOllama(
            model=self.config.llm.default_model,
            base_url=self.config.llm.ollama_base_url,
            temperature=self.config.llm.temperature
        )
        brave_path = "/usr/bin/brave-browser"
        self.browser = BrowserAgent(
            headless=True,
            executable_path=brave_path if os.path.exists(brave_path) else None
        )
        
        # Initialize Memory Subsystems
        self.working_memory = ShortTermMemory(capacity=self.config.memory.short_term_capacity)
        self.episodic_memory = EpisodicMemory()
        self.semantic_memory = SemanticMemory()
        self.procedural_memory = ProceduralMemory()
        
        # Initialize Phase 3 Subsystems
        self.identity = Identity()
        self.capabilities = Capabilities()
        self.history = AutobiographicalHistory()
        self.base_drives = BaseDrives()
        self.regulator = HomeostaticRegulation()
        
        # Initialize Phase 4 Subsystems
        self.sensory_abstraction = SensoryAbstractionLayer()
        self.multimodal_integration = MultiModalIntegration()
        self.world_model = WorldModel()
        self.predictive_processing = PredictiveProcessing()
        
        # Initialize Phase 5 Subsystems
        self.attention = AttentionMechanism()
        self.conscious_workspace = ConsciousWorkspace(
            llm=self.llm,
            episodic_memory=self.episodic_memory,
            semantic_memory=self.semantic_memory
        )

        self.unconscious_processing = UnconsciousProcessing()
        
        # Initialize Phase 6 Subsystems
        self.option_generator = OptionGenerator()
        self.option_evaluator = OptionEvaluator()
        self.risk_assessor = RiskAssessor()
        
        # Initialize Phase 7 Subsystems
        self.action_planner = ActionPlanner(llm=self.llm)

        self.action_executor = ActionExecutor(
            browser=self.browser,
            working_memory=self.working_memory,
            semantic_memory=self.semantic_memory,
            llm=self.llm
        )
        self.action_feedback = ActionFeedback(
            capabilities=self.capabilities,
            base_drives=self.base_drives
        )
        self.self_correction = SelfCorrection()

        
        # Initialize Phase 8 Subsystems
        self.affective_state = AffectiveState()
        self.emotion_regulation = EmotionRegulation()
        self.mood_model = MoodModel()
        
        # Initialize Phase 9 Subsystems
        self.nlu = NaturalLanguageUnderstanding()
        self.nlg = NaturalLanguageGenerator(llm=self.llm)
        self.dialogue_manager = DialogueManager()
        
        # Initialize Phase 10 Subsystems
        self.tom = TheoryOfMind()
        self.trust_model = TrustModel()
        self.collaborative_stance = CollaborativeStance()
        
        console.print(Panel.fit(
            f"[bold cyan]{self.config.agent_name}[/bold cyan]\n"
            f"Initializing cognitive architecture...",
            title="🧠 Human-Like Agent"
        ))
    
    def _build_graph(self) -> StateGraph:
        """
        Build the cognitive architecture as a LangGraph StateGraph.
        
        The graph structure represents the continuous cognitive loop:
        1. Regulate body/homeostasis
        2. Perceive (external + internal)
        3. Update memory
        4. Update self-model
        5. Update drives & goals
        6. Allocate attention
        7. Think & simulate
        8. Decide
        9. Act
        10. Learn from feedback
        11. Reflect
        12. Regulate emotions
        13. Check if rest needed
        """
        
        # Create the state graph
        graph = StateGraph(dict)  # We'll use dict for now, proper TypedDict later
        
        # Add nodes for each subsystem
        graph.add_node("regulate_body", self._regulate_body)
        graph.add_node("perceive", self._perceive)
        graph.add_node("update_memory", self._update_memory)
        graph.add_node("update_self", self._update_self)
        graph.add_node("update_drives", self._update_drives)
        graph.add_node("allocate_attention", self._allocate_attention)
        graph.add_node("think", self._think)
        graph.add_node("decide", self._decide)
        graph.add_node("act", self._act)
        graph.add_node("self_audit", self._self_audit)
        graph.add_node("learn", self._learn)

        graph.add_node("reflect", self._reflect)
        graph.add_node("regulate_emotions", self._regulate_emotions)
        graph.add_node("check_rest", self._check_rest)
        
        # Build the flow (sequential for now, will parallelize later)
        graph.add_edge(START, "regulate_body")
        graph.add_edge("regulate_body", "perceive")
        graph.add_edge("perceive", "update_memory")
        graph.add_edge("update_memory", "update_self")
        graph.add_edge("update_self", "update_drives")
        graph.add_edge("update_drives", "allocate_attention")
        graph.add_edge("allocate_attention", "think")
        graph.add_edge("think", "decide")
        graph.add_edge("decide", "act")
        graph.add_edge("act", "self_audit")
        graph.add_edge("self_audit", "learn")

        graph.add_edge("learn", "reflect")
        graph.add_edge("reflect", "regulate_emotions")
        graph.add_edge("regulate_emotions", "check_rest")
        
        # Conditional edge: rest or continue
        graph.add_conditional_edges(
            "check_rest",
            self._should_rest,
            {
                "rest": "rest",
                "continue": "regulate_body",  # Loop back
                "end": END
            }
        )
        
        graph.add_node("rest", self._rest)
        graph.add_edge("rest", "regulate_body")  # After rest, continue
        
        return graph
    
    # ==================== Subsystem Nodes ====================
    # These are placeholder implementations that will be replaced
    # with actual subsystem logic in later phases
    
    async def _regulate_body(self, state: dict) -> dict:
        """Regulate physiological state and homeostasis."""
        console.print("[dim]⚡ Regulating body...[/dim]")
        
        # Generate internal AgentState from dictionary
        # In the future, the whole graph should use structured state
        astate = AgentState(
            iteration=state.get("iteration", 0),
            energy=state.get("energy", 1.0),
            cognitive_load=state.get("cognitive_load", 0.0),
            arousal=state.get("arousal", 0.5)
        )
        
        # Use HomeostaticRegulation subsystem
        updates = await self.regulator.process(astate)
        
        state["iteration"] = astate.iteration + 1
        state.update(updates)
        
        return state
    
    async def _perceive(self, state: dict) -> dict:
        """Gather and process sensory input."""
        console.print("[dim]👁️  Perceiving...[/dim]")
        
        # Create an AgentState to pass around
        astate = AgentState(
            energy=state.get("energy", 1.0),
            sensory_input=state.get("sensory_input", {}),
            messages=state.get("messages", [])
        )
        
        # 1. Gather raw data (already partly done via browser last_outcome or mock input)

        # But we ensure it's in the state as sensory_input
        if not astate.sensory_input:
            astate.sensory_input = {"browser_content": "Waiting for observation."}
            
        # 2. Abstract sensory features
        sensory_updates = await self.sensory_abstraction.process(astate)
        for k, v in sensory_updates.items(): setattr(astate, k, v)
        
        # 3. Integrate into a gestalt
        gestalt_updates = await self.multimodal_integration.process(astate)
        for k, v in gestalt_updates.items(): setattr(astate, k, v)
        
        # 4. Update world model
        world_updates = await self.world_model.process(astate)
        for k, v in world_updates.items(): setattr(astate, k, v)
            
        # 5. Generate predictions and errors
        pred_updates = await self.predictive_processing.process(astate)
        for k, v in pred_updates.items(): setattr(astate, k, v)

        # Update the main state dictionary
        state["messages"] = astate.messages
        state["sensory_input"] = astate.sensory_input

        state["abstracted_sensory_features"] = getattr(astate, "abstracted_sensory_features", {})
        state["perceptual_gestalt"] = getattr(astate, "perceptual_gestalt", {})
        state["world_model"] = getattr(astate, "world_model", {})
        state["predictions"] = getattr(astate, "predictions", [])
        state["prediction_error"] = getattr(astate, "prediction_error", 0.0)
        
        # Automatically adjust cognitive load based on surprise (prediction error)
        state["cognitive_load"] = min(1.0, state.get("cognitive_load", 0.0) + state["prediction_error"] * 0.5)
        
        # 6. NLU: understand intent and sentiment from perceived text
        nlu_updates = await self.nlu.process(astate)
        for k, v in nlu_updates.items(): setattr(astate, k, v)
        state["nlu_result"] = astate.nlu_result
        
        # 7. Social Cognition (Phase 10)
        tom_updates = await self.tom.process(astate)
        for k, v in tom_updates.items(): setattr(astate, k, v)
        trust_updates = await self.trust_model.process(astate)
        for k, v in trust_updates.items(): setattr(astate, k, v)
        stance_updates = await self.collaborative_stance.process(astate)
        for k, v in stance_updates.items(): setattr(astate, k, v)
        
        state["tom_model"] = astate.tom_model
        state["trust_metric"] = astate.trust_metric
        state["social_stance"] = astate.social_stance
        
        return state
    
    async def _update_memory(self, state: dict) -> dict:
        """Store current experience in memory."""
        console.print("[dim]🧠 Updating memory...[/dim]")
        
        # 1. Update working memory with current sensory input
        await self.working_memory.store(
            data=state.get("sensory_input", {}),
            metadata={"iteration": state.get("iteration")}
        )
        
        # 2. Store full experience in episodic memory if an action was taken
        last_action = state.get("last_action")
        if last_action:
            import datetime
            exp = Experience(
                timestamp=datetime.datetime.now(),
                perception=state.get("sensory_input", {}),
                action=last_action,
                outcome=state.get("last_outcome", {}),
                emotional_valence=0.0,  # Placeholder for Phase 8
                importance=0.5          # Placeholder for focus/attention
            )
            await self.episodic_memory.store_experience(exp)
            
        return state
    
    async def _update_self(self, state: dict) -> dict:
        """Update self-model based on experiences."""
        console.print("[dim]🪞 Updating self-model...[/dim]")
        
        astate = AgentState(self_model=state.get("self_model", {}))
        
        # Sequentially process self-model components
        id_updates = await self.identity.process(astate)
        astate.self_model.update(id_updates.get("self_model", {}))
        
        cap_updates = await self.capabilities.process(astate)
        astate.self_model.update(cap_updates.get("self_model", {}))
        
        hist_updates = await self.history.process(astate)
        astate.self_model.update(hist_updates.get("self_model", {}))
        
        state["self_model"] = astate.self_model
        return state
    
    async def _update_drives(self, state: dict) -> dict:
        """Update drive levels and generate goals."""
        console.print("[dim]🎯 Updating drives...[/dim]")
        
        astate = AgentState(
            energy=state.get("energy", 1.0),
            drives=state.get("drives", {}),
            goals=state.get("goals", [])
        )
        
        updates = await self.base_drives.process(astate)
        
        state["drives"] = updates.get("drives", {})
        state["goals"] = updates.get("goals", [])
        
        if updates.get("goals") and len(updates.get("goals")) > len(astate.goals):
            latest = updates["goals"][-1]
            console.print(f"[yellow]🎯 New Goal: {latest['type']} ({latest['description']})[/yellow]")
            
        return state
    
    async def _think(self, state: dict) -> dict:
        """Process information and generate thoughts."""
        console.print("[cyan]💭 Thinking...[/cyan]")
        
        # Convert state dict to AgentState
        astate = AgentState(**{k: v for k, v in state.items() if k in AgentState.__dataclass_fields__})
        
        # 1. Unconscious Processing (System 1)
        unconscious_updates = await self.unconscious_processing.process(astate)
        for k, v in unconscious_updates.items(): setattr(astate, k, v)
        
        # 2. Attention Filtering
        attention_updates = await self.attention.process(astate)
        for k, v in attention_updates.items(): setattr(astate, k, v)
        
        # 3. Conscious Processing (System 2)
        conscious_updates = await self.conscious_workspace.process(astate)
        for k, v in conscious_updates.items(): setattr(astate, k, v)
        
        # Update state dictionary
        state["unconscious_heuristics"] = astate.unconscious_heuristics
        state["attention_focus"] = astate.attention_focus
        state["conscious_thoughts"] = astate.conscious_thoughts
        
        # Prepare context for decision making based on thoughts
        world_summary = str(state.get("world_model", {}))
        gestalt = str(state.get("perceptual_gestalt", {}))
        working_context = self.working_memory.get_context_string()
        
        context = f"""
Goals: {state.get('goals', [])}
Drives: {state.get('drives', {})}
Energy: {state.get('energy', 1.0):.2f}
Perceptual Gestalt: {gestalt}
World Model Focus: {world_summary}
Prediction Error (Surprise): {state.get('prediction_error', 0.0):.2f}
Recent Memory Context: {working_context}
Conscious Thoughts: {state["conscious_thoughts"]}
Unconscious Heuristics: {state["unconscious_heuristics"]}
Last Action: {state.get('last_action', {})}
Last Outcome: {state.get('last_outcome', {})}
"""
        state["thinking_context"] = context
        state["last_thought"] = state.get("conscious_thoughts", "I need to focus.")
        state["thoughts"] = state.get("thoughts", []) + [state["last_thought"]]
        
        console.print(f"  💡 Thought: [green]{state['last_thought'][:200]}...[/green]")
        
        return state

    async def _decide(self, state: dict) -> dict:
        """Generate, evaluate, and select the best action (Phase 6 pipeline)."""
        console.print("[cyan]⚖️  Deciding...[/cyan]")

        astate = AgentState(**{k: v for k, v in state.items() if k in AgentState.__dataclass_fields__})

        # 1. Generate candidate options
        gen_updates = await self.option_generator.process(astate)
        for k, v in gen_updates.items(): setattr(astate, k, v)

        # 2. Evaluate and score options
        eval_updates = await self.option_evaluator.process(astate)
        for k, v in eval_updates.items(): setattr(astate, k, v)

        # 3. Risk check
        risk_updates = await self.risk_assessor.process(astate)
        for k, v in risk_updates.items(): setattr(astate, k, v)

        best = astate.best_option or {"type": "reflect", "target": None}

        # Write decision back to state under the key _act expects
        state["best_option"] = best
        state["current_decision"] = best
        state["candidate_options"] = astate.candidate_options
        state["risk_level"] = astate.risk_level
        state["risk_blocked"] = astate.risk_blocked

        blocked_note = " [BLOCKED]" if astate.risk_blocked else ""
        console.print(f"  🎯 Decision: [yellow]{best.get('type')}[/yellow]{blocked_note} (score={best.get('score', best.get('priority', '?'))})")

        return state

    async def _act(self, state: dict) -> dict:
        """Execute chosen action via Phase 7 planner → executor pipeline."""
        console.print("[cyan]🏃 Acting...[/cyan]")

        astate = AgentState(**{k: v for k, v in state.items() if k in AgentState.__dataclass_fields__})

        # 1. Expand decision into plan
        plan_updates = await self.action_planner.process(astate)
        for k, v in plan_updates.items(): setattr(astate, k, v)

        plan_summary = [f"{s['step']}:{s['tool']}/{s['action']}" for s in astate.action_plan]
        console.print(f"  📋 Plan: [dim]{' → '.join(plan_summary)}[/dim]")

        # 2. Execute plan steps
        exec_updates = await self.action_executor.process(astate)
        for k, v in exec_updates.items(): setattr(astate, k, v)

        state["action_plan"] = astate.action_plan
        state["action_results"] = astate.action_results
        state["last_outcome"] = astate.last_outcome
        state["last_action"] = state.get("current_decision", {})

        outcome = astate.last_outcome or {}
        status = "✓" if outcome.get("success") else "✗"
        console.print(f"  {status} Outcome: [green]{outcome.get('details', '')}[/green]")

        return state
    
    async def _self_audit(self, state: dict) -> dict:
        """Audit action results for logical errors (Phase 15)."""
        console.print("[dim]🧐 Auditing action results...[/dim]")
        
        astate = AgentState(**{k: v for k, v in state.items() if k in AgentState.__dataclass_fields__})
        audit_updates = await self.self_correction.process(astate)
        
        state["self_correction"] = audit_updates.get("self_correction", {})
        
        if state["self_correction"].get("is_needed"):
            suggestions = state["self_correction"].get("suggestions", [])
            console.print(f"  [bold yellow]⚠️  Self-Correction Suggestion:[/bold yellow] {suggestions[0] if suggestions else 'None'}")
            
        return state
    
    async def _learn(self, state: dict) -> dict:

        """Convert action outcome into learning signal via ActionFeedback."""
        console.print("[dim]📚 Learning...[/dim]")

        astate = AgentState(**{k: v for k, v in state.items() if k in AgentState.__dataclass_fields__})
        feedback_updates = await self.action_feedback.process(astate)
        for k, v in feedback_updates.items(): setattr(astate, k, v)

        state["learning_signal"] = astate.learning_signal

        sig = astate.learning_signal or {}
        icon = "✓" if sig.get("success") else "✗"
        console.print(f"  {icon} Learning signal: {sig.get('action_type')} | skill={sig.get('skill_updated')}")
        return state
    
    async def _reflect(self, state: dict) -> dict:
        """Meta-cognitive reflection using NLG and dialogue management (Phase 9)."""
        console.print("[dim]🤔 Reflecting...[/dim]")

        astate = AgentState(**{k: v for k, v in state.items() if k in AgentState.__dataclass_fields__})

        # 1. Update dialogue state from NLU result
        dlg_updates = await self.dialogue_manager.process(astate)
        for k, v in dlg_updates.items(): setattr(astate, k, v)

        # 2. Generate a natural-language reflection via NLG
        nlg_updates = await self.nlg.process(astate)
        for k, v in nlg_updates.items(): setattr(astate, k, v)

        state["dialogue_state"] = astate.dialogue_state
        state["agent_reflection"] = astate.agent_reflection

        dlg = astate.dialogue_state or {}
        console.print(
            f"  💬 Dialogue: intent=[dim]{dlg.get('intent', '?')}[/dim]"
            f" action=[dim]{dlg.get('action', '?')}[/dim]"
        )
        console.print(f"  📖 Reflection: [italic]{(astate.agent_reflection or '')[:120]}...[/italic]")
        return state

    async def _regulate_emotions(self, state: dict) -> dict:
        """Compute, regulate, and track emotional state (Phase 8 pipeline)."""
        console.print("[dim]❤️  Regulating emotions...[/dim]")

        astate = AgentState(**{k: v for k, v in state.items() if k in AgentState.__dataclass_fields__})

        # 1. Compute current affect (valence / arousal)
        affect_updates = await self.affective_state.process(astate)
        for k, v in affect_updates.items(): setattr(astate, k, v)

        # 2. Apply regulation strategies if needed
        reg_updates = await self.emotion_regulation.process(astate)
        for k, v in reg_updates.items(): setattr(astate, k, v)

        # 3. Update sustained mood
        mood_updates = await self.mood_model.process(astate)
        for k, v in mood_updates.items(): setattr(astate, k, v)

        state["emotional_state"] = astate.emotional_state
        state["mood"] = astate.mood
        state["mood_drive_mods"] = astate.mood_drive_mods

        es = astate.emotional_state or {}
        m = astate.mood or {}
        console.print(
            f"  💛 Emotion: [yellow]{es.get('label', '?')}[/yellow]"
            f" (v={es.get('valence', 0):.2f} a={es.get('arousal', 0):.2f})"
            f"  Mood: [dim]{m.get('label', '?')}[/dim]"
            f"  Strategy: [dim]{es.get('regulation_strategy', 'none')}[/dim]"
        )
        return state

    
    async def _allocate_attention(self, state: dict) -> dict:
        """Determine what to focus on based on drives and thoughts."""
        console.print("[dim]🔍 Allocating attention...[/dim]")
        
        # Simple attention logic for Phase 1
        thought = state.get("last_thought", "")
        if thought:
            if "rest" in thought.lower() or "sleep" in thought.lower():
                state["focus"] = {"type": "internal", "target": "homeostasis"}
            elif "explore" in thought.lower() or "search" in thought.lower():
                state["focus"] = {"type": "external", "target": "browser"}
            else:
                state["focus"] = {"type": "general", "target": "mission"}
        else:
            state["focus"] = {"type": "general", "target": "initialization"}
            
        return state
    
    async def _check_rest(self, state: dict) -> dict:
        """Check if agent needs rest."""
        energy = state.get("energy", 1.0)
        state["needs_rest"] = energy < self.config.rest_threshold
        
        if state["needs_rest"]:
            console.print("[yellow]😴 Energy low, need rest[/yellow]")
        
        return state
    
    async def _rest(self, state: dict) -> dict:
        """Rest and consolidate memories."""
        console.print("[bold green]💤 Resting and consolidating...[/bold green]")
        
        # Restore energy
        state["energy"] = 1.0
        state["needs_rest"] = False
        
        return state
    
    def _should_rest(self, state: dict) -> str:
        """Decide whether to rest, continue, or end."""
        
        # Check if max iterations reached
        if state.get("iteration", 0) >= self.config.max_iterations:
            console.print("[bold red]⏹️  Max iterations reached[/bold red]")
            return "end"
        
        # Check if rest needed
        if state.get("needs_rest", False):
            return "rest"
        
        # Continue the loop
        return "continue"
    
    async def run(self, initial_state: dict = None, max_iterations: int = None):
        """
        Run the agent's cognitive loop.
        
        Args:
            initial_state: Initial state dictionary (optional)
            max_iterations: Override max iterations (optional)
        """
        
        if max_iterations:
            self.config.max_iterations = max_iterations
        
        # Compile the graph with checkpointing
        if self.compiled_graph is None:
            self.compiled_graph = self.graph.compile(checkpointer=self.checkpointer)
        
        # Initialize state
        state = initial_state or {
            "iteration": 0,
            "energy": 1.0,
            "cognitive_load": 0.0,
            "arousal": 0.5,
            "is_alive": True,
            "needs_rest": False,
            "drives": {"curiosity": 0.5, "security": 0.5, "social": 0.5},
            "goals": []
        }
        
        console.print(Panel.fit(
            f"[bold green]Starting cognitive loop[/bold green]\n"
            f"Max iterations: {self.config.max_iterations}\n"
            f"Initial energy: {state['energy']:.2f}",
            title="🚀 Launch"
        ))
        
        # Run the graph
        thread_config = {"configurable": {"thread_id": "human_agent_1"}}
        
        try:
            async for event in self.compiled_graph.astream(state, thread_config):
                # Event contains the state after each node
                pass
            
            console.print(Panel.fit(
                "[bold cyan]Agent loop completed[/bold cyan]",
                title="✅ Complete"
            ))
            
        except KeyboardInterrupt:
            console.print(Panel.fit(
                "[bold yellow]Agent interrupted by user[/bold yellow]",
                title="⚠️  Interrupted"
            ))
        except Exception as e:
            console.print(Panel.fit(
                f"[bold red]Error: {e}[/bold red]",
                title="❌ Error"
            ))
            raise
