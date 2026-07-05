from fastapi import APIRouter

from app.data.mock_data import COMPLAINTS
from app.schemas import Complaint

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/complaints", response_model=list[Complaint])
async def list_complaints():
    return [Complaint(**c) for c in COMPLAINTS]
