#!/usr/bin/env python3
"""
Extended test to demonstrate state tracking through the cognitive loop.
"""

import asyncio
from rich.console import Console
from rich.table import Table
from core.agent import HumanAgent


async def detailed_test():
    """Run agent with detailed state inspection."""
    console = Console()
    
    console.print("\n[bold cyan]═══ Detailed Agent Test ═══[/bold cyan]\n")
    
    # Create agent
    agent = HumanAgent()
    
    # Run for 3 iterations and inspect state changes
    initial_state = {
        "iteration": 0,
        "energy": 1.0,
        "is_alive": True,
        "needs_rest": False,
        "drives": {}
    }
    
    console.print("[yellow]Running agent for 3 iterations...[/yellow]\n")
    
    # Compile the graph
    agent.compiled_graph = agent.graph.compile(checkpointer=agent.checkpointer)
    thread_config = {"configurable": {"thread_id": "test_detailed"}}
    
    # Collect final state
    final_state = None
    iteration_count = 0
    
    async for event in agent.compiled_graph.astream(
        initial_state, 
        config=thread_config
    ):
        for node_name, node_state in event.items():
            if node_state.get("iteration"):
                iteration_count = node_state.get("iteration")
            final_state = node_state
            
        # Stop after 3 iterations
        if iteration_count >= 3:
            break
    
    # Display results
    console.print("\n[bold green]✓ Agent completed successfully![/bold green]\n")
    
    # Create results table
    table = Table(title="Agent State After 3 Iterations")
    table.add_column("Property", style="cyan")
    table.add_column("Value", style="yellow")
    
    if final_state:
        table.add_row("Iterations", str(final_state.get("iteration", 0)))
        table.add_row("Energy Level", f"{final_state.get('energy', 0):.3f}")
        table.add_row("Needs Rest", str(final_state.get("needs_rest", False)))
        table.add_row("Is Alive", str(final_state.get("is_alive", True)))
        
        drives = final_state.get("drives", {})
        if drives:
            for drive, level in drives.items():
                table.add_row(f"Drive: {drive}", f"{level:.2f}")
        
        last_action = final_state.get("last_action", {})
        if last_action:
            table.add_row("Last Action", str(last_action.get("type", "none")))
    
    console.print(table)
    console.print()
    
    # Verify critical features
    console.print("[bold cyan]Feature Verification:[/bold cyan]")
    checks = [
        ("StateGraph execution", final_state is not None),
        ("State persistence", final_state.get("iteration", 0) > 0),
        ("Energy tracking", final_state.get("energy", 0) < 1.0),
        ("Drive system", len(final_state.get("drives", {})) > 0),
        ("Action execution", final_state.get("last_action") is not None)
    ]
    
    for feature, passed in checks:
        status = "✓" if passed else "✗"
        color = "green" if passed else "red"
        console.print(f"  [{color}]{status}[/{color}] {feature}")
    
    console.print()


if __name__ == "__main__":
    asyncio.run(detailed_test())
