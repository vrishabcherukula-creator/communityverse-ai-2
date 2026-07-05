from fastapi import APIRouter

from app.data.mock_data import HEALTH_SCORE
from app.schemas import HealthScore

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/health-score", response_model=HealthScore)
async def health_score():
    return HealthScore(
        overall=HEALTH_SCORE["overall"],
        breakdown=HEALTH_SCORE["breakdown"],
        trend_7d=HEALTH_SCORE["trend_7d"],
    )
