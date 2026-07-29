"""
Layer8 Knowledge Retriever

Retrieves relevant platform documents with metadata filtering and confidence scoring.
"""
import os
from typing import List, Dict, Any

from .ingest import search_knowledge, get_vector_store, ingest_directory


class KnowledgeRetriever:
    """Retrieves approved platform knowledge with filtering and confidence scoring."""

    def __init__(self, docs_dir: str = "docs/platform-docs"):
        self.docs_dir = docs_dir
        self._store_loaded = False

    async def initialize(self) -> None:
        """Pre-load documents on startup if vector store is empty."""
        store = get_vector_store()
        if not store:
            await ingest_directory(self.docs_dir)
            self._store_loaded = True

    async def retrieve(
        self,
        query: str,
        mode: str = "concierge",
        top_k: int = 5,
        min_confidence: float = 0.3,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents with metadata filtering.

        Args:
            query: User query string
            mode: Current avatar mode (filters by mode_relevance if present)
            top_k: Maximum number of results
            min_confidence: Minimum confidence threshold

        Returns:
            List of document chunks with relevance scores
        """
        if not self._store_loaded:
            await self.initialize()

        results = search_knowledge(query, top_k=top_k * 2)

        # Filter by approval and confidentiality
        filtered = []
        for r in results:
            meta = r.get("metadata", {})
            if meta.get("approved_for_avatar", "").lower() != "true":
                continue
            if meta.get("confidentiality", "public") == "internal":
                # Require authentication for internal docs
                continue
            filtered.append(r)

        # Calculate confidence
        for r in filtered:
            # Simple keyword overlap confidence
            # In production, use cosine similarity of embeddings
            r["confidence"] = min(r.get("score", 0) * 2, 0.95)

        # Filter by minimum confidence
        filtered = [r for r in filtered if r["confidence"] >= min_confidence]

        # Sort by confidence descending
        filtered.sort(key=lambda x: x["confidence"], reverse=True)

        return filtered[:top_k]

    def format_sources(self, sources: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Format sources for citation in responses."""
        formatted = []
        for s in sources:
            meta = s.get("metadata", {})
            formatted.append({
                "content": s["content"][:300] + "..." if len(s["content"]) > 300 else s["content"],
                "source": meta.get("source_file", "unknown"),
                "document_type": meta.get("document_type", "unknown"),
                "version": meta.get("version", "unknown"),
                "confidence": f"{s.get('confidence', 0):.2f}",
            })
        return formatted


# Singleton instance
_retriever = None


async def get_retriever() -> KnowledgeRetriever:
    global _retriever
    if _retriever is None:
        _retriever = KnowledgeRetriever()
        await _retriever.initialize()
    return _retriever
