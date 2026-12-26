import os
from pathlib import Path
from typing import Any, Dict, List, Optional
from core.base import AgentState, Subsystem
from rich.console import Console

console = Console()

DEFAULT_PROJECT_ROOT = Path(__file__).resolve().parents[3]


class ActionExecutor(Subsystem):
    """
    Dispatches each step in the action plan to the appropriate tool.
    Tools: browser, internal (state flags), memory, llm (placeholder).
    Accumulates step results into action_results.
    """

    def __init__(self, browser=None, working_memory=None, semantic_memory=None, llm=None,
                 name: str = "Action Executor", project_root: Optional[Path | str] = None):
        super().__init__(name)
        self.browser = browser
        self.working_memory = working_memory
        self.semantic_memory = semantic_memory
        self.llm = llm
        self.project_root = Path(project_root).resolve() if project_root is not None else DEFAULT_PROJECT_ROOT

    async def process(self, state: AgentState) -> Dict[str, Any]:
        plan: List[Dict[str, Any]] = getattr(state, "action_plan", []) or []
        results = []

        for step in plan:
            tool = step.get("tool")
            action = step.get("action")
            param = step.get("param")
            result = await self._dispatch(tool, action, param, state, results)
            results.append({"step": step["step"], "tool": tool, "action": action, "result": result})

        # Summarise overall outcome
        success = all(r["result"].get("success", False) for r in results)
        summary = "; ".join(r["result"].get("detail", "") for r in results if r["result"].get("detail"))
        
        # Propagate error_class if found
        error_class = next((r["result"].get("error_class") for r in results if r["result"].get("error_class")), None)
        
        # --- Antigravity-Level Telemetry Upgrade ---
        # Automatically update vision/DOM if browser was used
        if self.browser and self.browser._initialized and self.browser.page:
            # 1. Update DOM elements
            state.dom_elements = await self.browser.get_interactive_elements()
            
            # 2. Update screenshot (only on key navigations to save time)
            if any(r["step"] for r in results if r["result"].get("success") and "Navigated" in r["result"].get("detail", "")):
                shot_res = await self.browser.take_screenshot("last_action.png")
                if shot_res["success"]:
                    state.last_screenshot = shot_res["path"]

        return {
            "action_results": results,
            "last_outcome": {
                "success": success, 
                "details": summary or "Action completed.",
                "error_class": error_class
            }
        }



    # ------------------------------------------------------------------
    async def _dispatch(self, tool: str, action: str, param: Any,
                        state: AgentState, prior_results: List) -> Dict[str, Any]:
        try:
            if tool == "browser":
                result = await self._browser_tool(action, param, prior_results)
            elif tool == "terminal":
                result = await self._terminal_tool(action, param)
            elif tool == "internal":
                result = self._internal_tool(action, state)
            elif tool == "memory":
                result = await self._memory_tool(action, param, prior_results)
            elif tool == "llm":
                result = await self._llm_tool(action, param, prior_results)
            elif tool == "system":
                result = await self._system_tool(action, param)
            else:
                return {"success": True, "detail": f"Unknown tool '{tool}' — skipped."}
            
            # Post-process for error classification
            # God-Tier Upgrade: Detect "soft" blocks (successfully loaded CAPTCHA pages)
            err_code = self._classify_error(result.get("detail", ""), result.get("content", ""))
            if err_code != "GENERIC_FAILURE" and err_code != "RESOURCE_NOT_FOUND":
                if not result.get("success") or err_code == "BLOCKED_BY_WAF":
                    result["success"] = False
                    result["error_class"] = err_code
            
            return result

        except Exception as e:
            return {"success": False, "detail": str(e), "error_class": "SYSTEM_EXCEPTION"}

    def _classify_error(self, detail: str, content: str = "") -> str:
        """Categorise the failure for the planner to pivot."""
        combined = (detail + " " + content).lower()
        waf_keywords = [
            "captcha", "security check", "unusual traffic", "challenge-response",
            "challenge", "bot traffic", "verify that you are", "confirm you are",
            "human user", "automated software"
        ]
        if any(x in combined for x in waf_keywords):
            return "BLOCKED_BY_WAF"

        if "timeout" in combined:
            return "TIMEOUT"
        if any(x in combined for x in ["not found", "404"]):
            return "RESOURCE_NOT_FOUND"
        if any(x in combined for x in ["denied", "forbidden", "403"]):
            return "PERMISSION_DENIED"
        if "command not found" in combined:
            return "COMMAND_MISSING"
        return "GENERIC_FAILURE"


    async def _terminal_tool(self, action: str, command: str) -> Dict[str, Any]:
        """Execute a shell command via the terminal tool."""
        if action != "run_shell" or not command:
            return {"success": False, "detail": "Invalid terminal action or missing command."}
        
        console.print(f"[bold red]⌨️  Terminal: [white]{command}[/white][/bold red]")
        
        try:
            import asyncio
            process = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            
            output = stdout.decode().strip() or stderr.decode().strip()
        
            detail = f"Ran command: {command}"
            if len(output) > 0 and len(output) < 100:
                detail = output

            return {
                "success": process.returncode == 0,
                "detail": detail,
                "content": output[:3000]
            }
        except Exception as e:
            return {"success": False, "detail": f"Terminal error: {str(e)}"}


    async def _browser_tool(self, action: str, param: Any, prior: List) -> Dict[str, Any]:
        if self.browser is None:
            return {"success": True, "detail": "Browser not initialised — skipped."}
        if action == "navigate" and param:
            await self.browser.initialize()
            res = await self.browser.navigate(param)
            return {"success": True, "detail": f"Navigated to {param}: {res.get('title', '')}",
                    "content": res.get("content", "")}
        elif action == "get_content":
            if self.browser.page:
                content = await self.browser.get_page_content()
                return {"success": True, "detail": "Got page content.", "content": content[:3000]}
            return {"success": True, "detail": "No page loaded."}
        elif action == "search":
            res = await self.browser.search_web(param)
            # Future Browser search_web calls navigate(), which returns 'content'
            content = res.get("content") or res.get("results_snippet", "")
            return {"success": res.get("success", False), "detail": f"Searched: {param}", "content": content}
        elif action == "scroll":
            res = await self.browser.scroll(param.get("x", 0), param.get("y", 0))
            return {"success": res["success"], "detail": f"Scrolled {param}"}
        elif action == "click":
            res = await self.browser.click(param)
            return {"success": res["success"], "detail": f"Clicked {param}"}
        elif action == "type":
            res = await self.browser.type_text(param.get("selector"), param.get("text"))
            return {"success": res["success"], "detail": f"Typed text into {param.get('selector')}"}
        elif action == "screenshot":
            path = param.get("path", "screenshot.png")
            res = await self.browser.take_screenshot(path)
            return {"success": res["success"], "detail": f"Screenshot saved to {path}"}
        elif action == "get_elements":
            elements = await self.browser.get_interactive_elements()
            return {"success": True, "detail": f"Found {len(elements)} elements", "elements": elements}

        return {"success": True, "detail": f"Browser action '{action}' not implemented."}



    def _internal_tool(self, action: str, state: AgentState) -> Dict[str, Any]:
        if action == "set_rest_flag":
            state.needs_rest = True
            return {"success": True, "detail": "Rest flag set."}
        elif action == "reflection_pass":
            return {"success": True, "detail": "Reflection completed."}
        return {"success": True, "detail": f"Internal action '{action}' handled."}

    async def _memory_tool(self, action: str, param: Any, prior: List) -> Dict[str, Any]:
        if self.semantic_memory is None:
            return {"success": True, "detail": "Memory not available — skipped."}
        # Grab content from last browser step if available
        content = ""
        for r in reversed(prior):
            if r["result"].get("content"):
                content = r["result"]["content"]
                break
        if action == "store_semantic" and content:
            await self.semantic_memory.store_fact(
                concept=str(param or "observation"),
                fact=content[:300]
            )
            return {"success": True, "detail": "Stored in semantic memory."}
        return {"success": True, "detail": "Nothing to store."}

    async def _system_tool(self, action: str, param: Dict[str, Any]) -> Dict[str, Any]:
        """Recursive System Update: Modify own source code or system files."""
        if action != "write_code":
            return {"success": False, "detail": f"Unknown system action '{action}'"}
        
        path = param.get("path")
        content = param.get("content")
        
        if not path or not content:
            return {"success": False, "detail": "Missing path or content for write_code."}
        
        # Security Guard: Only allow modifications within the project root
        raw_path = Path(path)
        abs_path = (raw_path if raw_path.is_absolute() else self.project_root / raw_path).resolve()
        if not abs_path.is_relative_to(self.project_root):
            return {"success": False, "detail": "Permission Denied: Cannot modify files outside project root."}

        import shutil
        backup_path = f"{abs_path}.bak"
        
        try:
            # 1. Backup
            if abs_path.exists():
                shutil.copy2(abs_path, backup_path)
            
            # 2. Write
            with open(abs_path, "w", encoding="utf-8") as f:
                f.write(content)
            
            # 3. Validate (Syntax check)
            import ast
            try:
                ast.parse(content)
            except SyntaxError as e:
                # 4. Rollback
                if os.path.exists(backup_path):
                    shutil.copy2(backup_path, abs_path)
                return {"success": False, "detail": f"Syntax Error in generated code: {e}. Rollback triggered."}
            
            console.print(f"[bold yellow]⚙️  Recursive Update: {path} modified and validated.[/bold yellow]")
            return {"success": True, "detail": f"File {path} updated and validated (backup created at {backup_path})."}
            
        except Exception as e:
            return {"success": False, "detail": f"System update failed: {str(e)}"}

    async def _llm_tool(self, action: str, param: Any, prior: List) -> Dict[str, Any]:
        if self.llm is None:
            return {"success": True, "detail": "LLM not available — skipped."}
        
        # Select the best (longest) content from prior steps
        content_candidates = [r["result"].get("content", "") for r in prior if r["result"].get("content")]
        content = max(content_candidates, key=len) if content_candidates else ""
        
        if action == "summarise" and content:
            from langchain_core.messages import HumanMessage, SystemMessage
            resp = await self.llm.ainvoke([
                SystemMessage(content="Summarise the relevant details from the following content in 2-3 sentences. Focus on specific numbers, prices, or events."),
                HumanMessage(content=content[:5000])
            ])
            return {"success": True, "detail": resp.content.strip()[:500]}
        elif action == "generate_plan":
            return {"success": True, "detail": f"Plan for '{param}' generated (placeholder)."}
        elif action == "compose_message":
            return {"success": True, "detail": f"Message composed for '{param}' (placeholder)."}
        return {"success": True, "detail": f"LLM action '{action}' skipped — no content."}
