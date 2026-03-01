from typing import Any, Dict, List, Optional
from datetime import datetime
from core.base import MemoryInterface

class ShortTermMemory(MemoryInterface):
    """
    Working memory buffer.
    Holds immediate context, recent experiences, and current focus.
    Has limited capacity (like human working memory ~7 items).
    """
    
    def __init__(self, capacity: int = 10):
        self.capacity = capacity
        self.buffer: List[Dict[str, Any]] = []
        
    async def store(self, data: Dict[str, Any], metadata: Optional[Dict[str, Any]] = None):
        """Add item to working memory buffer, dropping oldest if at capacity."""
        item = {
            "timestamp": datetime.now().isoformat(),
            "data": data,
            "metadata": metadata or {}
        }
        
        self.buffer.append(item)
        
        # Enforce capacity by removing oldest items
        if len(self.buffer) > self.capacity:
            self.buffer = self.buffer[-self.capacity:]
            
    async def retrieve(self, query: Dict[str, Any], k: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve from working memory. 
        Since it's small, we just return the most recent items or text match.
        """
        # For simple short-term memory, just return the most recent k items
        # A more advanced version would filter by query
        return self.buffer[-k:] if k > 0 else self.buffer
        
    async def consolidate(self):
        """
        Consolidation processes (run during rest) use this buffer 
        to move important items to long-term/episodic memory.
        """
        pass
        
    def get_context_string(self) -> str:
        """Format the working memory for LLM context."""
        if not self.buffer:
            return "No recent context."
            
        context = []
        for i, item in enumerate(self.buffer):
            data_str = str(item["data"])[:200]  # Truncate long strings
            context.append(f"[-{len(self.buffer)-i}]: {data_str}")
            
        return "\n".join(context)
        
    def clear(self):
        """Clear the working memory (e.g. after sleep/consolidation)."""
        self.buffer = []
