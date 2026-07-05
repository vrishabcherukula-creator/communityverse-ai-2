from fastapi import APIRouter

from app.data.mock_data import ALERTS
from app.schemas import Alert

router = APIRouter(prefix="/api/alerts", tags=["alerts"])


@router.get("", response_model=list[Alert])
async def list_alerts():
    """Powers the Smart Alerts feed. In production this would be pushed via
    WebSocket/SSE rather than polled — see README for the upgrade path."""
    return [Alert(id=a["id"], severity=a["severity"], title=a["title"], source=a["source"],
                  zone_id=a.get("zone_id"), created_at=a["created_at"]) for a in ALERTS]
