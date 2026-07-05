from fastapi import APIRouter, HTTPException

from app.data.mock_data import ZONES, get_zone
from app.schemas import Zone

router = APIRouter(prefix="/api/zones", tags=["zones"])


@router.get("", response_model=list[Zone])
async def list_zones():
    """Powers the Digital Twin Map's zone markers."""
    return [Zone(**z) for z in ZONES]


@router.get("/{zone_id}", response_model=Zone)
async def get_zone_detail(zone_id: str):
    zone = get_zone(zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")
    return Zone(**zone)
