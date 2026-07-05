"""
In-memory data mirroring the frontend prototype's mock data exactly, so the
existing HTML/React demo can be pointed at this API with zero visual change.

Replace `ZONES`/`ALERTS`/`COMPLAINTS` with real queries once ingestion
pipelines exist (weather API, traffic sensors, 311 complaint systems, etc.).
Everything downstream (routers, simulation engine, Gemini prompts) reads
through these functions, so swapping the source is a one-file change.
"""
from datetime import datetime, timedelta

ZONES = [
    {"id": "riverside", "name": "Riverside District", "population": 24500, "risk": "crit",
     "flood_risk": 88, "aqi": 142, "response_time_min": 14, "open_complaints": 37},
    {"id": "downtown", "name": "Downtown Core", "population": 41200, "risk": "high",
     "flood_risk": 54, "aqi": 98, "response_time_min": 8, "open_complaints": 52},
    {"id": "northgate", "name": "Northgate Heights", "population": 15800, "risk": "low",
     "flood_risk": 12, "aqi": 41, "response_time_min": 11, "open_complaints": 9},
    {"id": "eastpark", "name": "East Park", "population": 19200, "risk": "mod",
     "flood_risk": 36, "aqi": 66, "response_time_min": 10, "open_complaints": 21},
    {"id": "harborview", "name": "Harborview", "population": 22100, "risk": "high",
     "flood_risk": 71, "aqi": 88, "response_time_min": 16, "open_complaints": 44},
    {"id": "millcreek", "name": "Mill Creek", "population": 17600, "risk": "mod",
     "flood_risk": 29, "aqi": 58, "response_time_min": 9, "open_complaints": 18},
    {"id": "suburbwest", "name": "Suburb West", "population": 26900, "risk": "low",
     "flood_risk": 8, "aqi": 33, "response_time_min": 7, "open_complaints": 6},
]

ALERTS = [
    {"id": "AL-1001", "severity": "crit", "title": "Flash flood warning — Riverside District",
     "source": "Hydrology feed", "zone_id": "riverside", "created_at": datetime.utcnow() - timedelta(minutes=2)},
    {"id": "AL-1002", "severity": "high", "title": "Hospital capacity at 94% — St. Mary General",
     "source": "Healthcare network", "zone_id": "downtown", "created_at": datetime.utcnow() - timedelta(minutes=12)},
    {"id": "AL-1003", "severity": "mod", "title": "Traffic congestion building on Route 9",
     "source": "Traffic sensors", "zone_id": "downtown", "created_at": datetime.utcnow() - timedelta(minutes=28)},
    {"id": "AL-1004", "severity": "high", "title": "Air quality declining in Downtown Core",
     "source": "Environmental sensors", "zone_id": "downtown", "created_at": datetime.utcnow() - timedelta(minutes=41)},
    {"id": "AL-1005", "severity": "low", "title": "Water main maintenance completed — Mill Creek",
     "source": "Utilities", "zone_id": "millcreek", "created_at": datetime.utcnow() - timedelta(hours=1)},
]

COMPLAINTS = [
    {"id": "CMP-4471", "category": "Flooding", "zone_id": "riverside", "priority": "crit", "status": "In Progress", "age_hours": 2},
    {"id": "CMP-4468", "category": "Road Damage", "zone_id": "downtown", "priority": "high", "status": "Assigned", "age_hours": 5},
    {"id": "CMP-4462", "category": "Noise", "zone_id": "eastpark", "priority": "low", "status": "Open", "age_hours": 24},
    {"id": "CMP-4459", "category": "Water Quality", "zone_id": "harborview", "priority": "high", "status": "In Progress", "age_hours": 26},
    {"id": "CMP-4451", "category": "Street Lighting", "zone_id": "millcreek", "priority": "mod", "status": "Resolved", "age_hours": 72},
    {"id": "CMP-4447", "category": "Air Quality", "zone_id": "downtown", "priority": "high", "status": "Open", "age_hours": 96},
]

HEALTH_SCORE = {
    "overall": 78,
    "breakdown": {"safety": 82, "infrastructure": 71, "sustainability": 76, "resource_access": 69},
    "trend_7d": [70, 72, 73, 74, 76, 77, 78],
}


def get_zone(zone_id: str) -> dict | None:
    return next((z for z in ZONES if z["id"] == zone_id), None)


def community_snapshot_text() -> str:
    """Flattens current state into plain text for injection into Gemini prompts.

    Keeping this as one function means every AI-facing endpoint (chat,
    simulation narrative, action-plan generation) grounds itself on the same
    facts, so answers stay consistent with the dashboard.
    """
    lines = ["ZONES:"]
    for z in ZONES:
        lines.append(
            f"- {z['name']} ({z['id']}): risk={z['risk']}, flood_risk={z['flood_risk']}%, "
            f"aqi={z['aqi']}, response_time={z['response_time_min']}min, "
            f"population={z['population']}, open_complaints={z['open_complaints']}"
        )
    lines.append("\nACTIVE ALERTS:")
    for a in ALERTS:
        lines.append(f"- [{a['severity'].upper()}] {a['title']} (source: {a['source']})")
    lines.append(f"\nCOMMUNITY HEALTH SCORE: {HEALTH_SCORE['overall']}/100")
    return "\n".join(lines)
