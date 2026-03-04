"""
Browser action subsystem - enables web browsing like Antigravity.
Uses Playwright for browser automation.
"""

import asyncio
from typing import Dict, Any, Optional
from playwright.async_api import async_playwright, Browser, Page, BrowserContext
from rich.console import Console

console = Console()


class BrowserAgent:
    """
    Browser control subsystem for web interaction.
    Similar to how Antigravity controls browsers.
    """
    
    def __init__(self, headless: bool = False, executable_path: Optional[str] = None):
        self.headless = headless
        self.executable_path = executable_path
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self._initialized = False
    
    async def initialize(self):
        """Start browser and create context."""
        if self._initialized:
            return
        
        console.print(f"[cyan]🌐 Starting browser ({self.executable_path or 'default'})...[/cyan]")
        self.playwright = await async_playwright().start()
        
        launch_kwargs = {"headless": self.headless}
        if self.executable_path:
            launch_kwargs["executable_path"] = self.executable_path
            
        self.browser = await self.playwright.chromium.launch(**launch_kwargs)
        self.context = await self.browser.new_context()
        self.page = await self.context.new_page()
        self._initialized = True
        console.print("[green]✓ Browser ready![/green]")
    
    async def navigate(self, url: str) -> Dict[str, Any]:
        """Navigate to a URL."""
        await self.initialize()
        
        console.print(f"[cyan]🔗 Navigating to: {url}[/cyan]")
        try:
            response = await self.page.goto(url, wait_until="domcontentloaded", timeout=10000)
            title = await self.page.title()
            
            return {
                "success": True,
                "url": url,
                "title": title,
                "status": response.status if response else None
            }
        except Exception as e:
            console.print(f"[red]✗ Navigation failed: {e}[/red]")
            return {
                "success": False,
                "url": url,
                "error": str(e)
            }
    
    async def get_page_content(self) -> str:
        """Get the text content of the current page."""
        if not self.page:
            return ""
        
        try:
            # Get main text content
            content = await self.page.inner_text("body")
            return content[:2000]  # Limit to 2000 chars
        except:
            return ""
    
    async def click(self, selector: str) -> Dict[str, Any]:
        """Click an element on the page."""
        if not self.page:
            return {"success": False, "error": "No page loaded"}
        
        console.print(f"[cyan]👆 Clicking: {selector}[/cyan]")
        try:
            await self.page.click(selector, timeout=5000)
            return {"success": True, "selector": selector}
        except Exception as e:
            console.print(f"[red]✗ Click failed: {e}[/red]")
            return {"success": False, "selector": selector, "error": str(e)}
    
    async def type_text(self, selector: str, text: str) -> Dict[str, Any]:
        """Type text into an input field."""
        if not self.page:
            return {"success": False, "error": "No page loaded"}
        
        console.print(f"[cyan]⌨️  Typing into {selector}: {text}[/cyan]")
        try:
            await self.page.fill(selector, text)
            return {"success": True, "selector": selector, "text": text}
        except Exception as e:
            return {"success": False, "selector": selector, "error": str(e)}
    
    async def search_web(self, query: str) -> Dict[str, Any]:
        """Perform a web search."""
        await self.initialize()
        
        console.print(f"[cyan]🔍 Searching for: {query}[/cyan]")
        
        # Navigate to DuckDuckGo HTML (easier for scraping)
        search_url = f"https://html.duckduckgo.com/html/?q={query.replace(' ', '+')}"
        nav_result = await self.navigate(search_url)
        
        if not nav_result["success"]:
            return nav_result
        
        # Wait for results
        await asyncio.sleep(2)
        
        # Get snippet of results
        content = await self.page.inner_text("body")
        
        return {
            "success": True,
            "query": query,
            "url": search_url,
            "results_snippet": content[:1500]
        }


    
    async def press_key(self, key: str) -> Dict[str, Any]:
        """Press a keyboard key."""
        if not self.page:
            return {"success": False, "error": "No page loaded"}
        
        console.print(f"[cyan]⌨️  Pressing key: {key}[/cyan]")
        try:
            await self.page.keyboard.press(key)
            return {"success": True, "key": key}
        except Exception as e:
            return {"success": False, "key": key, "error": str(e)}
            
    async def scroll(self, delta_x: int, delta_y: int) -> Dict[str, Any]:
        """Scroll the page."""
        if not self.page:
            return {"success": False, "error": "No page loaded"}
        
        console.print(f"[cyan]↕️  Scrolling: {delta_x}, {delta_y}[/cyan]")
        try:
            await self.page.mouse.wheel(delta_x, delta_y)
            return {"success": True, "delta_x": delta_x, "delta_y": delta_y}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def get_page_metadata(self) -> Dict[str, Any]:
        """Get information about the current page (URL, title, state)."""
        if not self.page:
            return {}
            
        return {
            "url": self.page.url,
            "title": await self.page.title(),
            "viewport": self.page.viewport_size
        }
    
    async def close(self):
        """Close the browser."""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        self._initialized = False
        console.print("[dim]Browser closed[/dim]")
    
    async def __aenter__(self):
        await self.initialize()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
