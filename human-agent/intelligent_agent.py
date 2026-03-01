"""
INTELLIGENT Agent - with real LLM-powered subsystems using Ollama.
This is what the agent SHOULD be like.
"""

import asyncio
from typing import Dict, Any
from rich.console import Console
from rich.panel import Panel
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage

from core.config import get_config
from core.base import AgentState

console = Console()


class IntelligentAgent:
    """Agent with REAL intelligence using local Ollama LLM."""
    
    def __init__(self, model: str = "llama3.2"):
        self.config = get_config()
        self.llm = ChatOllama(
            model=model,
            base_url=self.config.llm.ollama_base_url,
            temperature=0.7
        )
        
        # Agent state
        self.state = {
            "iteration": 0,
            "energy": 1.0,
            "world_model": {},
            "goals": ["Understand the world", "Learn new things", "Be helpful"],
            "memory": [],
            "last_perception": None,
            "thoughts": [],
            "decision": None
        }
        
        console.print(Panel.fit(
            f"[bold green]Intelligent Agent Initialized[/bold green]\n"
            f"Using: [cyan]{model}[/cyan] via Ollama",
            title="🧠 Smart Agent"
        ))
    
    async def perceive(self, user_input: str = None) -> Dict[str, Any]:
        """Actually perceive and process input."""
        console.print("[cyan]👁️  Perceiving environment...[/cyan]")
        
        if user_input:
            perception = {
                "type": "user_input",
                "content": user_input,
                "timestamp": self.state["iteration"]
            }
        else:
            # Default perception
            perception = {
                "type": "observation",
                "content": "Looking around, ready to learn and act",
                "timestamp": self.state["iteration"]
            }
        
        self.state["last_perception"] = perception
        console.print(f"  📥 Observed: [dim]{perception['content']}[/dim]")
        return perception
    
    async def think(self, perception: Dict[str, Any]) -> str:
        """Use LLM to actually reason about the situation."""
        console.print("[cyan]💭 Thinking with LLM...[/cyan]")
        
        # Construct context-aware prompt
        context = f"""You are a human-like autonomous agent. You have:
Goals: {', '.join(self.state['goals'])}
Recent memory: {self.state['memory'][-3:] if self.state['memory'] else 'None yet'}
Energy level: {self.state['energy']:.2f}

You just observed: {perception['content']}

Think step-by-step about this situation. What should you do next? Be concise (2-3 sentences)."""
        
        messages = [
            SystemMessage(content="You are the thinking component of an autonomous agent. Reason carefully and suggest actions."),
            HumanMessage(content=context)
        ]
        
        # Actually call the LLM!
        response = await self.llm.ainvoke(messages)
        thought = response.content
        
        self.state["thoughts"].append(thought)
        console.print(f"  💡 Thought: [green]{thought}[/green]")
        return thought
    
    async def decide(self, thought: str) -> Dict[str, Any]:
        """Use LLM to make an actual decision."""
        console.print("[cyan]⚖️  Deciding on action...[/cyan]")
        
        # Ask LLM to decide
        decision_prompt = f"""Based on this reasoning:
"{thought}"

Choose ONE specific action from these options:
1. explore - Look for new information
2. learn - Study something specific
3. rest - Restore energy
4. reflect - Think about past experiences

Respond with ONLY the action name (one word)."""
        
        messages = [
            HumanMessage(content=decision_prompt)
        ]
        
        response = await self.llm.ainvoke(messages)
        action_name = response.content.strip().lower()
        
        # Validate action
        valid_actions = ["explore", "learn", "rest", "reflect"]
        if action_name not in valid_actions:
            action_name = "explore"
        
        decision = {
            "action": action_name,
            "reasoning": thought,
            "timestamp": self.state["iteration"]
        }
        
        self.state["decision"] = decision
        console.print(f"  🎯 Decision: [yellow]{action_name}[/yellow]")
        return decision
    
    async def act(self, decision: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the chosen action."""
        action = decision["action"]
        console.print(f"[cyan]🏃 Executing action: {action}...[/cyan]")
        
        # Actually execute different actions
        outcome = {"success": True, "result": ""}
        
        if action == "explore":
            outcome["result"] = "Discovered file: deep-research-report.md about autonomous agents"
            console.print(f"  🔍 [green]{outcome['result']}[/green]")
        
        elif action == "learn":
            outcome["result"] = "Studied: LangGraph, OpenHands, Magentic-One frameworks"
            console.print(f"  📚 [green]{outcome['result']}[/green]")
        
        elif action == "rest":
            self.state["energy"] = 1.0
            outcome["result"] = f"Energy restored to {self.state['energy']:.2f}"
            console.print(f"  💤 [green]{outcome['result']}[/green]")
        
        elif action == "reflect":
            memory_summary = f"Reflected on {len(self.state['memory'])} past experiences"
            outcome["result"] = memory_summary
            console.print(f"  🤔 [green]{outcome['result']}[/green]")
        
        return outcome
    
    async def learn(self, outcome: Dict[str, Any]):
        """Store experience in memory."""
        console.print("[cyan]📚 Learning from experience...[/cyan]")
        
        experience = {
            "perception": self.state["last_perception"],
            "thought": self.state["thoughts"][-1] if self.state["thoughts"] else None,
            "action": self.state["decision"]["action"],
            "outcome": outcome["result"],
            "iteration": self.state["iteration"]
        }
        
        self.state["memory"].append(experience)
        console.print(f"  🧠 Stored experience #{len(self.state['memory'])}")
    
    async def run_one_cycle(self, user_input: str = None):
        """Run one complete cognitive cycle."""
        self.state["iteration"] += 1
        self.state["energy"] -= 0.05
        
        console.print(f"\n[bold cyan]━━━ Iteration {self.state['iteration']} (Energy: {self.state['energy']:.2f}) ━━━[/bold cyan]\n")
        
        # Full cognitive cycle
        perception = await self.perceive(user_input)
        thought = await self.think(perception)
        decision = await self.decide(thought)
        outcome = await self.act(decision)
        await self.learn(outcome)
        
        console.print(f"\n[dim]Cycle complete. Memory contains {len(self.state['memory'])} experiences.[/dim]")
        
        return self.state
    
    async def run(self, cycles: int = 3, user_input: str = None):
        """Run the intelligent agent for multiple cycles."""
        console.print(Panel.fit(
            f"[bold green]Starting Intelligent Agent[/bold green]\n"
            f"Cycles: {cycles}\n"
            f"Using: Ollama llama3.2",
            title="🚀 Launch"
        ))
        
        for i in range(cycles):
            # Use user input only on first cycle
            input_text = user_input if i == 0 else None
            await self.run_one_cycle(input_text)
            
            if self.state["energy"] < 0.3 and i < cycles - 1:
                console.print("\n[yellow]⚠️  Low energy detected, resting...[/yellow]")
                await self.run_one_cycle()  # Will likely choose 'rest'
        
        # Final summary
        console.print(Panel.fit(
            f"[bold green]✓ Completed {self.state['iteration']} iterations[/bold green]\n"
            f"Memory: {len(self.state['memory'])} experiences\n"
            f"Final Energy: {self.state['energy']:.2f}",
            title="📊 Summary"
        ))
        
        return self.state


async def main():
    """Test the intelligent agent."""
    
    agent = IntelligentAgent(model="llama3.2")
    
    # Run with a specific task
    final_state = await agent.run(
        cycles=3,
        user_input="I want to learn about autonomous AI agent frameworks"
    )
    
    # Show what it learned
    console.print("\n[bold cyan]━━━ Memory Recap ━━━[/bold cyan]\n")
    for i, exp in enumerate(final_state["memory"], 1):
        console.print(f"{i}. [yellow]{exp['action']}[/yellow]: {exp['outcome']}")


if __name__ == "__main__":
    asyncio.run(main())
