import asyncio
import sys
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

from core.agent import HumanAgent
from core.base import AgentState

console = Console()

async def interactive_loop():
    console.print(Panel.fit(
        "[bold magenta]god[/bold magenta]\n"
        "[dim]Full 10-Phase Cognitive Architecture[/dim]\n"
        "Type 'quit' or 'exit' to stop.",
        title="🧠 Live Agent Test"
    ))

    # Initialize the fully integrated agent
    agent = HumanAgent()
    agent.compiled_graph = agent.graph.compile(checkpointer=agent.checkpointer)
    
    # Set the initial state for the agent's lifetime
    state = {
        "iteration": 0,
        "energy": 1.0,
        "cognitive_load": 0.0,
        "arousal": 0.5,
        "is_alive": True,
        "needs_rest": False,
        "sensory_input": {},
        "messages": [],
        "drives": {"curiosity": 0.7, "survival": 0.1, "social": 0.5},
        "goals": [],
    }


    while True:
        try:
            # 1. Get user input
            user_input = Prompt.ask("\n[bold cyan]You[/bold cyan]")
            
            if user_input.lower() in ["quit", "exit"]:
                console.print("[yellow]Shutting down agent simulation...[/yellow]")
                break
                
            # 2. Feed text into the agent's sensory input and message history
            from langchain_core.messages import HumanMessage
            if "messages" not in state:
                 state["messages"] = []
            state["messages"].append(HumanMessage(content=user_input))
            state["sensory_input"] = {"text": user_input}

            
            # 3. Step the agent forward exactly one single iteration
            # We use stream() to step through the graph so we can capture the final state
            console.print("\n[dim]--- Agent Processing ---[/dim]")
            
            final_state = state
            async for step_result in agent.compiled_graph.astream(state, config={"configurable": {"thread_id": "live_test"}}):
                # Langgraph returns a dict with the node name as key and the new state as value
                for node_name, updated_state in step_result.items():
                    final_state = updated_state
            
            # 4. Display the agent's response/reflection
            reflection = final_state.get("agent_reflection", "")
            if reflection:
                console.print(f"\n[bold magenta]god (Internal Reflection):[/bold magenta] [italic]{reflection}[/italic]")
                
            decision = final_state.get("current_decision", {})
            action_type = decision.get("type", "none")
            console.print(f"[bold magenta]god (Action Taken):[/bold magenta] {action_type}")
            
            # 5. Show internal telemetry (Phase 8 Emotion & Phase 10 Social)
            es = final_state.get("emotional_state", {})
            stance = final_state.get("social_stance", {})
            trust = final_state.get("trust_metric", {})
            
            telemetry = (
                f"[dim]Emotion:[/dim] {es.get('label', 'none')} "
                f"[dim]Stance:[/dim] {stance.get('mode', 'none')} "
                f"[dim]Trust:[/dim] {trust.get('level', 0.5):.2f}"
            )
            console.print(f"[{telemetry}]")
            
            # Carry state forward to the next turn
            state = final_state
            state["iteration"] = state.get("iteration", 0) + 1
            
        except KeyboardInterrupt:
            console.print("\n[yellow]Interrupted by user. Shutting down...[/yellow]")
            break
        except Exception as e:
            console.print(f"\n[red]Error during agent execution: {e}[/red]")
            console.print("[dim]Hint: Is Ollama running and the correct model pulled? (`systemctl status ollama` / `ollama list`)[/dim]")

if __name__ == "__main__":
    # Workaround for some environments (like browser tests) that have running loops
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(interactive_loop())
