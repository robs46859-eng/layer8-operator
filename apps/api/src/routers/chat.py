from fastapi import APIRouter, HTTPException
from typing import List

from src.models.schemas import ChatMessage

router = APIRouter()


@router.get("/history/{session_id}")
async def get_chat_history(session_id: str) -> dict:
    return {"session_id": session_id, "messages": []}
