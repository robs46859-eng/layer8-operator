from fastapi import APIRouter, HTTPException
from typing import List, Optional

from src.models.schemas import OperationalMemory

router = APIRouter()


@router.post("/query")
async def query_knowledge(q: str, top_k: int = 5):
    return {"query": q, "results": [], "top_k": top_k}


@router.post("/memory", response_model=OperationalMemory)
async def store_memory(memory: OperationalMemory):
    return memory


@router.get("/memory")
async def get_memories(
    session_id: Optional[str] = None,
    user_id: Optional[str] = None,
    limit: int = 20,
) -> List[OperationalMemory]:
    return []
