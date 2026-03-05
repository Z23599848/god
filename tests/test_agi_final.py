import asyncio
import os
import shutil
from rich.console import Console
from core.agent import HumanAgent

console = Console()

async def run_agi_test():
    console.print("[bold magenta]=== INITIALIZING FINAL AGI STRESS TEST ===[/bold magenta]")
    
    test_dir = "/tmp/agi_test_repo"
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)

    agent = HumanAgent()
    
    # We give the agent a complex, multi-tool, high-level objective.
    # It must figure out HOW to do this autonomously.
    objective = (
        "Search the web for the 'LangChain' GitHub repository URL. "
        f"Then, use the terminal to git clone that repository into {test_dir}. "
        "Finally, read its README and output a 2-sentence summary of what it is."
    )
    
    console.print(f"[bold cyan]Mission:[/bold cyan] {objective}\n")
    
    full_state = {
        "iteration": 0,
        "energy": 1.0,
        "cognitive_load": 0.0,
        "arousal": 0.5,
        "is_alive": True,
        "needs_rest": False,
        "drives": {"curiosity": 0.8, "security": 0.5, "social": 0.5},
        "goals": [{"type": "research", "target": objective, "priority": 1.0}],
        "sensory_input": {"text": objective}
    }
    
    try:
        # Run the agent autonomously for up to 15 iterations
        await agent.run(initial_state=full_state, max_iterations=15)
        
        console.print("\n[bold magenta]=== AGI TEST CONCLUDED ===[/bold magenta]")
        
        # Verify the success
        if os.path.exists(os.path.join(test_dir, "README.md")):
            console.print("[bold green]✅ SUCCESS: Repository was successfully cloned! The agent demonstrated autonomous tool synergy (Browser + Terminal).[/bold green]")
        else:
            console.print("[bold red]❌ FAILURE: The repository was not cloned. The agent failed to complete the synergistic task.[/bold red]")
            
    except Exception as e:
        import traceback
        console.print(f"[bold red]❌ FATAL ERROR DURING EXECUTION: {e}[/bold red]")
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(run_agi_test())
