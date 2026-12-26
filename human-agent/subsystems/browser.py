"""
Browser action subsystem - enables web browsing like Antigravity.
Uses Playwright for browser automation.
"""

from __future__ import annotations

import asyncio
import random
from typing import Dict, Any, Optional, List, TYPE_CHECKING
from rich.console import Console

if TYPE_CHECKING:
    from playwright.async_api import Browser, Page, BrowserContext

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
    
    async def _human_delay(self, min_ms: int = 200, max_ms: int = 800):
        """Simulate human processing time with real randomness."""
        delay = random.uniform(min_ms, max_ms) / 1000.0
        await asyncio.sleep(delay)

    async def initialize(self):
        """Start browser and create context with stealth/human-like headers."""
        if self._initialized:
            return
        
        from playwright.async_api import async_playwright

        console.print(f"[cyan]🌐 Starting Future Browser...[/cyan]")
        self.playwright = await async_playwright().start()
        
        launch_kwargs = {"headless": self.headless}
        if self.executable_path:
            launch_kwargs["executable_path"] = self.executable_path
            
        self.browser = await self.playwright.chromium.launch(**launch_kwargs)
        
        # Use a high-fidelity human user agent
        self.context = await self.browser.new_context(
            user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            viewport={"width": 1920, "height": 1080},
            device_scale_factor=1,
        )
        self.page = await self.context.new_page()
        self._initialized = True
        console.print("[green]✓ Future Browser ready (High Stealth).[/green]")

    async def navigate(self, url: str) -> Dict[str, Any]:
        """Navigate to a URL with human-like delay."""
        await self.initialize()
        await self._human_delay(800, 2000)
        
        console.print(f"[cyan]🔗 Navigating to: {url}[/cyan]")
        try:
            response = await self.page.goto(url, wait_until="networkidle", timeout=30000)
            await self._human_delay(500, 1200) # Wait for page to 'settle'
            title = await self.page.title()
            content = await self.page.inner_text("body")
            
            return {
                "success": True,
                "url": url,
                "title": title,
                "content": content[:5000],
                "status": response.status if response else None 
            }

        except Exception as e:
            console.print(f"[red]✗ Navigation failed: {e}[/red]")
            return {"success": False, "url": url, "error": str(e)}

    async def click(self, selector: str) -> Dict[str, Any]:
        """Click an element with mouse jitter and hover."""
        if not self.page: return {"success": False, "error": "No page"}
        
        try:
            # 1. Human-like hover first
            element = self.page.locator(selector).first
            box = await element.bounding_box()
            if box:
                # Move to slightly offset center (jitter)
                await self.page.mouse.move(box["x"] + box["width"]/2, box["y"] + box["height"]/2, steps=10)
            
            await self._human_delay(200, 600)
            await self.page.click(selector, timeout=5000)
            return {"success": True, "selector": selector}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def type_text(self, selector: str, text: str) -> Dict[str, Any]:
        """Type text with realistic key-down delays."""
        if not self.page: return {"success": False, "error": "No page"}
        
        console.print(f"[cyan]⌨️  Human-typing into {selector}...[/cyan]")
        try:
            await self.page.click(selector)
            await self._human_delay(50, 150)
            # Type character-by-character with realistic variance
            for char in text:
                await self.page.keyboard.type(char, delay=random.randint(30, 120))
            
            return {"success": True, "text": text}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def search_web(self, query: str) -> Dict[str, Any]:
        """Perform a web search with human-like behavior."""
        await self.initialize()
        console.print(f"[cyan]🔍 Searching for: {query}[/cyan]")
        
        # Navigate to search engine with human delay
        search_url = f"https://html.duckduckgo.com/html/?q={query.replace(' ', '+')}"
        return await self.navigate(search_url)

    async def press_key(self, key: str) -> Dict[str, Any]:
        """Press a keyboard key."""
        if not self.page: return {"success": False, "error": "No page"}
        console.print(f"[cyan]⌨️  Pressing key: {key}[/cyan]")
        try:
            await self.page.keyboard.press(key)
            return {"success": True, "key": key}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def scroll(self, delta_x: int, delta_y: int) -> Dict[str, Any]:
        """Scroll the page."""
        if not self.page: return {"success": False, "error": "No page"}
        console.print(f"[cyan]↕️  Scrolling: {delta_x}, {delta_y}[/cyan]")
        try:
            await self.page.mouse.wheel(delta_x, delta_y)
            await self._human_delay(200, 500)
            return {"success": True, "delta_x": delta_x, "delta_y": delta_y}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def _human_mouse_move(self, x: int, y: int):
        """Move mouse with human-like speed and slight curves."""
        await self.page.mouse.move(x, y, steps=15)
        await self._human_delay(100, 300)

    async def take_screenshot(self, path: str = "screenshot.png") -> Dict[str, Any]:
        """Take a screenshot for visual grounding."""
        if not self.page: return {"success": False, "error": "No page"}
        try:
            await self.page.screenshot(path=path)
            console.print(f"[green]📸 Screenshot saved to {path}[/green]")
            return {"success": True, "path": path}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def get_interactive_elements(self) -> List[Dict[str, Any]]:
        """Extract interactive elements (Antigravity-style)."""
        if not self.page: return []
        
        # JS to find interactive elements
        js = """
        () => {
            const elements = [];
            const select = 'button, a, input, [role="button"], [onclick]';
            document.querySelectorAll(select).forEach(el => {
                const rect = el.getBoundingClientRect();
                if (rect.width > 0 && rect.height > 0 && window.getComputedStyle(el).visibility !== 'hidden') {
                    elements.push({
                        tag: el.tagName,
                        text: el.innerText || el.value || el.placeholder || el.ariaLabel,
                        x: rect.x + rect.width / 2,
                        y: rect.y + rect.height / 2,
                        selector: el.id ? `#${el.id}` : el.className ? `.${el.className.split(' ').join('.')}` : null
                    });
                }
            });
            return elements.slice(0, 50); // Limit to top 50
        }
        """
        try:
            return await self.page.evaluate(js)
        except:
            return []

    async def get_content(self) -> str:

        """Alias for get_page_content for executor compatibility."""
        return await self.get_page_content()

    async def get_page_content(self) -> str:
        """Get text content (standard interaction)."""
        if not self.page: return ""
        try:
            return await self.page.inner_text("body")
        except:
            return ""


    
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
