import networkx as nx
from typing import Any, Dict, List
from core.base import AgentState, Subsystem

class WorldModel(Subsystem):
    """
    Maintains the subjective representation of the agent's environment.
    Uses a graph-based structure (NetworkX) to track entities and relationships.
    """
    
    def __init__(self, name: str = "World Model"):
        super().__init__(name)
        # Graph to represent entities (nodes) and relationships (edges)
        self.knowledge_graph = nx.DiGraph()
        
        # Initialize basic world state
        self.knowledge_graph.add_node("Self", type="agent")
        self.knowledge_graph.add_node("World", type="environment")
        self.knowledge_graph.add_edge("Self", "World", relation="exists_in")
        
    async def process(self, state: AgentState) -> Dict[str, Any]:
        """Update world model based on the current perceptual gestalt."""
        
        gestalt = getattr(state, "perceptual_gestalt", {}) if isinstance(state, AgentState) else state.get("perceptual_gestalt", {})
        
        # In a full robust implementation, we'd use NLP to extract entities here.
        # For Phase 4 MVP, we will do targeted entity extraction from the browser context
        if gestalt.get("primary_focus") == "reading_web":
            context_str = gestalt.get("context", "")
            
            # Simple heuristic: treat capitalization or URLs as entities
            if "http" in context_str:
                self.knowledge_graph.add_node("CurrentPage", type="url")
                self.knowledge_graph.add_edge("Self", "CurrentPage", relation="is_viewing")
                
        # Export a simplified view of the world model for the agent state
        world_view = {
            "entities_count": self.knowledge_graph.number_of_nodes(),
            "relationships_count": self.knowledge_graph.number_of_edges(),
            "current_context_nodes": list({n for n, d in self.knowledge_graph.out_degree() if d > 0})
        }
        
        return {"world_model": world_view}
        
    def get_graph_summary(self) -> str:
        """Helper to get a text summary of the world graph."""
        return nx.info(self.knowledge_graph) if hasattr(nx, 'info') else f"Graph with {self.knowledge_graph.number_of_nodes()} nodes and {self.knowledge_graph.number_of_edges()} edges"
