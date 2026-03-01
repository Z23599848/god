"""
Demo: Intelligent Agent with Browser Capabilities
Shows the agent browsing the web like Antigravity does.
"""

import asyncio
from rich.console import Console
from rich.panel import Panel
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage
from subsystems.browser import BrowserAgent

console = Console()


class WebBrowsingAgent:
    """Intelligent agent that can browse the web."""
    
    def __init__(self, model: str = "llama3.2"):
        self.llm = ChatOllama(
            model=model,
            base_url="http://localhost:11434",
            temperature=0.7
        )
        # Use existing Brave browser to bypass Playwright download issues
        self.browser = BrowserAgent(
            headless=True, 
            executable_path="/usr/bin/brave-browser"
        )
        self.memory = []
        
        console.print(Panel.fit(
            f"[bold green]Web-Browsing Agent Initialized[/bold green]\n"
            f"LLM: [cyan]{model}[/cyan]\n"
            f"Browser: [cyan]Chromium (Playwright)[/cyan]",
            title="🌐 Browsing Agent"
        ))
    
    async def think_about_browsing(self, goal: str, current_page: str = None) -> str:
        """Use LLM to decide what to do on the web."""
        
        context = f"""You are a web-browsing autonomous agent. 

Goal: {goal}
Current page: {current_page or "None - need to navigate"}

What should you do next? Choose ONE action:
- navigate <url> - Go to a specific website
- search <query> - Search the web for information  
- click <description> - Click something on the current page
- read - Read and analyze the current page content
- done - Goal is complete

Respond with ONLY the action in the format above (e.g., "search autonomous agents")."""
        
        messages = [HumanMessage(content=context)]
        response = await self.llm.ainvoke(messages)
        
        return response.content.strip()
    
    async def execute_browsing_task(self, goal: str):
        """Execute a web browsing task with LLM + browser."""
        
        console.print(Panel.fit(
            f"[bold]Task:[/bold] {goal}",
            title="🎯 Mission"
        ))
        
        await self.browser.initialize()
        current_url = None
        
        for step in range(5):  # Max 5 steps
            console.print(f"\n[bold cyan]━━━ Step {step + 1} ━━━[/bold cyan]\n")
            
            # Think about what to do
            console.print("[yellow]💭 Agent is thinking...[/yellow]")
            action = await self.think_about_browsing(goal, current_url)
            console.print(f"[green]💡 Decision: {action}[/green]\n")
            
            # Parse and execute action
            if action.startswith("navigate "):
                url = action.replace("navigate ", "").strip()
                result = await self.browser.navigate(url)
                if result["success"]:
                    current_url = url
                    console.print(f"✓ Now at: {result['title']}")
                    self.memory.append(f"Navigated to {url}: {result['title']}")
            
            elif action.startswith("search "):
                query = action.replace("search ", "").strip()
                result = await self.browser.search_web(query)
                if result["success"]:
                    current_url = result["url"]
                    console.print(f"✓ Search results loaded")
                    console.print(f"[dim]{result['results_snippet'][:200]}...[/dim]")
                    self.memory.append(f"Searched for: {query}")
            
            elif action == "read":
                content = await self.browser.get_page_content()
                console.print(f"[cyan]📄 Reading page...[/cyan]")
                console.print(f"[dim]{content[:300]}...[/dim]")
                
                # Ask LLM to summarize what it learned
                summary_prompt = f"Summarize the key information from this webpage in 1-2 sentences:\n\n{content[:1000]}"
                messages = [HumanMessage(content=summary_prompt)]
                summary = await self.llm.ainvoke(messages)
                
                console.print(f"\n[green]🧠 Learned: {summary.content}[/green]")
                self.memory.append(f"Read and learned: {summary.content}")
            
            elif action == "done":
                console.print("[bold green]✓ Agent says task is complete![/bold green]")
                break
            
            else:
                console.print(f"[yellow]⚠️  Unknown action: {action}[/yellow]")
            
            await asyncio.sleep(1)
        
        # Take final screenshot
        await self.browser.screenshot("/home/oem/god/human-agent/agent_browsing.png")
        
        # Close browser
        await self.browser.close()
        
        # Show what agent learned
        console.print("\n" + "="*70)
        console.print(Panel.fit(
            "[bold]What the agent did:[/bold]\n" + 
            "\n".join(f"{i+1}. {m}" for i, m in enumerate(self.memory)),
            title="🧠 Memory"
        ))


async def main():
    """Demo the web-browsing agent."""
    
    agent = WebBrowsingAgent()
    
    # Give it a web task
    await agent.execute_browsing_task(
        "Find information about LangGraph framework and what it's used for"
    )
    
    console.print("\n[bold green]✓ Demo complete! Check agent_browsing.png for screenshot.[/bold green]")


if __name__ == "__main__":
    asyncio.run(main())
