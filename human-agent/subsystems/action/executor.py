from typing import Any, Dict, List
from core.base import AgentState, Subsystem


class ActionExecutor(Subsystem):
    """
    Dispatches each step in the action plan to the appropriate tool.
    Tools: browser, internal (state flags), memory, llm (placeholder).
    Accumulates step results into action_results.
    """

    def __init__(self, browser=None, working_memory=None, semantic_memory=None, llm=None,
                 name: str = "Action Executor"):
        super().__init__(name)
        self.browser = browser
        self.working_memory = working_memory
        self.semantic_memory = semantic_memory
        self.llm = llm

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
        return {
            "action_results": results,
            "last_outcome": {"success": success, "details": summary or "Action completed."}
        }

    # ------------------------------------------------------------------
    async def _dispatch(self, tool: str, action: str, param: Any,
                        state: AgentState, prior_results: List) -> Dict[str, Any]:
        try:
            if tool == "browser":
                return await self._browser_tool(action, param, prior_results)
            elif tool == "internal":
                return self._internal_tool(action, state)
            elif tool == "memory":
                return await self._memory_tool(action, param, prior_results)
            elif tool == "llm":
                return await self._llm_tool(action, param, prior_results)
            else:
                return {"success": True, "detail": f"Unknown tool '{tool}' — skipped."}
        except Exception as e:
            return {"success": False, "detail": str(e)}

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
                return {"success": True, "detail": "Got page content.", "content": content[:500]}
            return {"success": True, "detail": "No page loaded."}
        elif action == "search":
            url = f"https://www.google.com/search?q={param}" if param else "https://www.google.com"
            await self.browser.initialize()
            res = await self.browser.navigate(url)
            return {"success": True, "detail": f"Searched: {param}", "content": res.get("content", "")}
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

    async def _llm_tool(self, action: str, param: Any, prior: List) -> Dict[str, Any]:
        if self.llm is None:
            return {"success": True, "detail": "LLM not available — skipped."}
        content = ""
        for r in reversed(prior):
            if r["result"].get("content"):
                content = r["result"]["content"]
                break
        if action == "summarise" and content:
            from langchain_core.messages import HumanMessage, SystemMessage
            resp = await self.llm.ainvoke([
                SystemMessage(content="Summarise the following web content in 2-3 sentences."),
                HumanMessage(content=content[:1000])
            ])
            return {"success": True, "detail": resp.content.strip()[:300]}
        elif action == "generate_plan":
            return {"success": True, "detail": f"Plan for '{param}' generated (placeholder)."}
        elif action == "compose_message":
            return {"success": True, "detail": f"Message composed for '{param}' (placeholder)."}
        return {"success": True, "detail": f"LLM action '{action}' skipped — no content."}
