from fastapi import APIRouter, HTTPException

from app.schemas import ChatRequest, ChatResponse
from app.services.reasoning_engine import answer_chat_question

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """Natural-language entry point: 'What should I focus on today?',
    'What if rainfall increases by 40%?', etc. See app/services/prompts.py
    for how grounding + explainability are enforced."""
    try:
        return await answer_chat_question(req.message)
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))
