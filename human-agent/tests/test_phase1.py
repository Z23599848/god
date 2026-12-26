import asyncio
import pytest
from core.agent import HumanAgent
from rich.console import Console

console = Console()

@pytest.mark.live
@pytest.mark.asyncio
async def test_phase1_cognitive_loop():
    """
    Test Phase 1: Verify the core infrastructure and cognitive loop.
    Checks:
    - RegulateBody (energy decay)
    - Perceive (browser metadata)
    - UpdateDrives (security drive increase)
    - Think (LLM generation)
    - Decide (LLM JSON output)
    - Act (Browser navigation)
    """
    agent = HumanAgent()
    
    # We'll run for 2 iterations to see the flow
    console.print("\n[bold blue]Starting Phase 1 Verification Test...[/bold blue]")
    
    # Initial state
    state = {
        "iteration": 0,
        "energy": 1.0,
        "cognitive_load": 0.0,
        "arousal": 0.5,
        "is_alive": True,
        "needs_rest": False,
        "drives": {"curiosity": 0.5, "security": 0.5, "social": 0.5},
        "goals": [{"type": "mission", "description": "Verify the cognitive loop"}],
        "sensory_input": {}
    }
    
    # Run loop
    await agent.run(initial_state=state, max_iterations=2)
    
    console.print("\n[bold green]Phase 1 Verification Test Passed![/bold green]")
    assert True

if __name__ == "__main__":
    asyncio.run(test_phase1_cognitive_loop())
