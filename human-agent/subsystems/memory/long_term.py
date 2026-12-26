import uuid
from typing import Any, Dict, List, Optional
from datetime import datetime
from core.config import get_config
from core.base import MemoryInterface

class LongTermMemory(MemoryInterface):
    """
    Long-term storage backed by ChromaDB.
    Uses vector embeddings for semantic similarity search.
    """
    
    def __init__(self, collection_name: str = "long_term_memory"):
        import chromadb
        self.config = get_config()
        self.client = chromadb.PersistentClient(path=str(self.config.memory.chromadb_path))
        
        # Create or get the collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        
    async def store(self, data: Dict[str, Any], metadata: Optional[Dict[str, Any]] = None):
        """Store an item in long term memory."""
        # We need a text representation for the embedding
        text_content = data.get("content") or data.get("text") or str(data)
        
        # Generate a unique ID
        item_id = f"mem_{datetime.now().timestamp()}_{uuid.uuid4().hex[:8]}"
        
        # Prepare metadata (ChromaDB requires primitives)
        meta = {}
        if metadata:
            for k, v in metadata.items():
                if isinstance(v, (str, int, float, bool)):
                    meta[k] = v
                elif v is not None:
                    # Stringify dicts and lists to avoid ChromaDB ValueError
                    import json
                    try:
                        meta[k] = json.dumps(v)
                    except:
                        meta[k] = str(v)
        
        meta["timestamp"] = datetime.now().isoformat()
        
        # For dicts in data, we might want to store the original dict as a string in metadata
        if isinstance(data, dict):
            # Keep flat primitives in metadata
            for k, v in data.items():
                if isinstance(v, (str, int, float, bool)):
                    meta[f"data_{k}"] = v
        
        self.collection.add(
            documents=[text_content],
            metadatas=[meta],
            ids=[item_id]
        )
        
    async def retrieve(self, query: Dict[str, Any], k: int = 5) -> List[Dict[str, Any]]:
        """Retrieve by semantic similarity."""
        query_text = query.get("text") or str(query)
        
        results = self.collection.query(
            query_texts=[query_text],
            n_results=k
        )
        
        memories = []
        if results and results["documents"] and results["documents"][0]:
            docs = results["documents"][0]
            metas = results["metadatas"][0] if results["metadatas"] else [{}] * len(docs)
            
            for doc, meta in zip(docs, metas):
                memories.append({
                    "content": doc,
                    "metadata": meta
                })
                
        return memories
        
    async def consolidate(self):
        """Long term memory consolidation involves fading/compressing old or unimportant memories."""
        pass
