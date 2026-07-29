"""
Knowledge ingestion pipeline for Layer8 Operator.

Usage:
    python -m src.knowledge.ingest --docs-dir docs/platform-docs/

This script reads markdown documents, chunks them, generates embeddings,
and stores them in the vector database with proper metadata.
"""
import argparse
import asyncio
import hashlib
import os
import re
from pathlib import Path
from typing import List, Dict, Any

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings

# Simple in-memory store for local dev; swap for Pinecone/Chroma in production
VECTOR_STORE: List[Dict[str, Any]] = []


def parse_frontmatter(content: str) -> tuple[Dict[str, str], str]:
    """Extract YAML frontmatter from markdown."""
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            frontmatter = {}
            for line in parts[1].strip().split("\n"):
                if ":" in line:
                    key, value = line.split(":", 1)
                    frontmatter[key.strip()] = value.strip()
            return frontmatter, parts[2].strip()
    return {}, content


def chunk_document(text: str, doc_id: str, metadata: Dict[str, str]) -> List[Dict[str, Any]]:
    """Split document into chunks with metadata."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100,
        separators=["\n## ", "\n### ", "\n\n", "\n", " ", ""],
    )
    chunks = splitter.split_text(text)

    results = []
    for i, chunk in enumerate(chunks):
        chunk_id = f"{doc_id}-{i}"
        results.append({
            "id": chunk_id,
            "content": chunk,
            "metadata": {
                **metadata,
                "chunk_index": i,
                "total_chunks": len(chunks),
            },
        })
    return results


async def generate_embeddings(chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Generate embeddings for chunks using OpenAI."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("WARNING: No OPENAI_API_KEY. Using dummy embeddings.")
        for chunk in chunks:
            chunk["embedding"] = [0.0] * 1536  # OpenAI ada-002 dimension
        return chunks

    embeddings = OpenAIEmbeddings(model="text-embedding-3-small", api_key=api_key)
    texts = [c["content"] for c in chunks]
    vectors = await embeddings.aembed_documents(texts)

    for chunk, vector in zip(chunks, vectors):
        chunk["embedding"] = vector

    return chunks


def validate_metadata(metadata: Dict[str, str], filename: str) -> bool:
    """Ensure document has required metadata."""
    required = ["approved_for_avatar", "document_type"]
    missing = [r for r in required if r not in metadata]
    if missing:
        print(f"SKIP {filename}: missing metadata {missing}")
        return False
    if metadata.get("approved_for_avatar", "").lower() != "true":
        print(f"SKIP {filename}: not approved_for_avatar")
        return False
    return True


async def ingest_document(filepath: Path) -> List[Dict[str, Any]]:
    """Ingest a single markdown document."""
    content = filepath.read_text(encoding="utf-8")
    metadata, body = parse_frontmatter(content)

    if not validate_metadata(metadata, filepath.name):
        return []

    doc_id = hashlib.sha256(filepath.name.encode()).hexdigest()[:12]
    metadata["source_file"] = filepath.name
    metadata["doc_id"] = doc_id

    chunks = chunk_document(body, doc_id, metadata)
    chunks = await generate_embeddings(chunks)

    return chunks


async def ingest_directory(docs_dir: str) -> int:
    """Ingest all markdown documents in a directory."""
    global VECTOR_STORE
    VECTOR_STORE = []

    docs_path = Path(docs_dir)
    if not docs_path.exists():
        print(f"Directory not found: {docs_dir}")
        return 0

    files = list(docs_path.glob("*.md"))
    print(f"Found {len(files)} markdown files in {docs_dir}")

    total_chunks = 0
    for filepath in files:
        chunks = await ingest_document(filepath)
        VECTOR_STORE.extend(chunks)
        total_chunks += len(chunks)
        print(f"Ingested {filepath.name}: {len(chunks)} chunks")

    print(f"\nTotal chunks in vector store: {total_chunks}")
    return total_chunks


def get_vector_store() -> List[Dict[str, Any]]:
    """Return the current vector store."""
    return VECTOR_STORE


def search_knowledge(query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """Simple keyword search fallback for local dev."""
    results = []
    query_words = query.lower().split()

    for doc in VECTOR_STORE:
        score = 0
        content_lower = doc["content"].lower()
        for word in query_words:
            if word in content_lower:
                score += 1
        if score > 0:
            results.append({
                **doc,
                "score": score / len(query_words),
            })

    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest documents into Layer8 knowledge store")
    parser.add_argument("--docs-dir", default="docs/platform-docs", help="Directory containing markdown docs")
    args = parser.parse_args()

    asyncio.run(ingest_directory(args.docs_dir))
