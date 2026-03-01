"""
Proof of Concept: Agent with ACTUAL thinking using LLM.
This demonstrates what ONE intelligent subsystem looks like.
"""

import asyncio
import os
from rich.console import Console
from langchain_ollama import ChatOllama
from core.config import get_config

console = Console()


class IntelligentThinkingDemo:
    """Demonstrates what the 'think' subsystem would look like with real LLM."""
    
    def __init__(self):
        self.config = get_config()
        self.llm = ChatOllama(
            model=self.config.llm.default_model,
            base_url=self.config.llm.ollama_base_url,
            temperature=0.7
        )
        self.has_llm = True
    
    async def think_with_placeholders(self, observation: str):
        """Current implementation - just logs."""
        console.print("[dim]💭 Thinking...[/dim]")
        return {"thought": "placeholder", "reasoning": "none"}
    
    async def think_with_intelligence(self, observation: str, goals: list):
        """What it SHOULD do - actual LLM reasoning."""
        
        if not self.has_llm:
            console.print("[yellow]⚠ No API key - showing what WOULD happen[/yellow]")
            return {
                "thought": f"I would reason about: {observation}",
                "reasoning": "Would use GPT-4 to analyze situation and plan actions",
                "simulated": True
            }
        
        console.print("[cyan]💭 Actually thinking with LLM...[/cyan]")
        
        # Construct prompt
        system_prompt = """You are the 'thinking' subsystem of a human-like autonomous agent.
Your job is to reason about observations and determine what to do next.
Be concise but insightful. Think step-by-step."""
        
        user_prompt = f"""
Observation: {observation}
Current Goals: {', '.join(goals)}

Reason about this situation and suggest what the agent should do next.
"""
        
        # Actually call LLM
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        response = await self.llm.ainvoke(messages)
        
        return {
            "thought": response.content,
            "reasoning": "Used GPT-4 for actual reasoning",
            "simulated": False
        }


async def compare_thinking():
    """Compare placeholder vs intelligent thinking."""
    
    console.print(Panel.fit(
        "[bold cyan]Comparison: Placeholder vs Intelligent Thinking[/bold cyan]",
        title="🧠 Intelligence Test"
    ))
    
    demo = IntelligentThinkingDemo()
    
    scenario = {
        "observation": "Found a file called 'deep-research-report.md' about autonomous agents",
        "goals": ["Learn about AI agent frameworks", "Understand best practices"]
    }
    
    # Test 1: Placeholder
    console.print("\n[bold yellow]━━━ Current: Placeholder Thinking ━━━[/bold yellow]\n")
    result1 = await demo.think_with_placeholders(scenario["observation"])
    console.print(f"Thought: [red]{result1['thought']}[/red]")
    console.print(f"Reasoning: [red]{result1['reasoning']}[/red]")
    
    # Test 2: Intelligent
    console.print("\n[bold green]━━━ With Intelligence: Real LLM Reasoning ━━━[/bold green]\n")
    console.print(f"Observation: [dim]{scenario['observation']}[/dim]")
    console.print(f"Goals: [dim]{scenario['goals']}[/dim]\n")
    
    result2 = await demo.think_with_intelligence(
        scenario["observation"],
        scenario["goals"]
    )
    
    if result2.get("simulated"):
        console.print(f"💭 [yellow]{result2['thought']}[/yellow]")
        console.print(f"ℹ️  [yellow]{result2['reasoning']}[/yellow]")
        console.print("\n[yellow]To see REAL reasoning, add your OpenAI API key to .env file[/yellow]")
    else:
        console.print(f"💭 Actual LLM Response:\n[green]{result2['thought']}[/green]")
        console.print(f"\nℹ️  {result2['reasoning']}")
    
    console.print("\n" + "="*70 + "\n")
    
    # Summary
    console.print(Panel.fit(
        "[bold]Difference:[/bold]\n"
        f"• Placeholder = [red]Returns static string[/red]\n"
        f"• Intelligent = [green]Uses local LLM ({self.config.llm.default_model}) to reason contextually[/green]\n\n"
        "[bold]Current Status:[/bold]\n"
        "• Core architecture is connected to Ollama\n"
        "• Subsystems are being implemented in Phases 2-8\n"
        "• You can change models in the .env file\n\n"
        "[cyan]Antigravity's brain is now local![/cyan]",
        title="📊 Summary"
    ))


if __name__ == "__main__":
    asyncio.run(compare_thinking())
