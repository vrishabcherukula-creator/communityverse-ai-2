"""
Orchestration layer between raw data, the deterministic simulation engine,
and Gemini. Routers should call functions here rather than calling
gemini_service or simulation_engine directly — this is where "grounding"
happens (injecting live context) and where we'd add caching/guardrails later
(e.g. rejecting a Gemini answer that cites a zone that doesn't exist).
"""
from app.data.mock_data import community_snapshot_text, ZONES
from app.schemas import ChatResponse, ReasoningStep, ActionPlanSuggestion, SimulationRequest, SimulationResponse
from app.services import gemini_service
from app.services.simulation_engine import run_simulation


async def answer_chat_question(user_message: str) -> ChatResponse:
    context = community_snapshot_text()
    raw = await gemini_service.chat_reply(user_message, context)

    plan = None
    if raw.get("suggested_plan"):
        plan = ActionPlanSuggestion(**raw["suggested_plan"])

    return ChatResponse(
        reply=raw["reply"],
        reasoning_chain=[ReasoningStep(**s) for s in raw.get("reasoning_chain", [])],
        confidence=raw.get("confidence", 50),
        suggested_plan=plan,
        citations=raw.get("citations", []),
    )


async def run_scenario_and_explain(req: SimulationRequest) -> SimulationResponse:
    result = run_simulation(req)

    scenario_desc = (
        f"Rainfall +{req.rainfall_increase_pct}%, "
        f"hospital_offline={req.hospital_offline}, road_closure={req.road_closure}, "
        f"staffing={req.staffing_pct}%"
    )
    computed = {
        "projected_health_score": result.projected_health_score,
        "baseline_health_score": result.baseline_health_score,
        "projected_response_time_min": result.projected_response_time_min,
        "residents_at_elevated_risk": result.residents_at_elevated_risk,
        "zones_entering_critical": result.zones_entering_critical,
    }
    narrative = await gemini_service.narrate_simulation(scenario_desc, computed)
    result.ai_narrative = narrative
    return result


async def generate_plan_for_zone(zone_id: str) -> dict:
    zone = next((z for z in ZONES if z["id"] == zone_id), None)
    if not zone:
        raise ValueError(f"Unknown zone: {zone_id}")

    risk_summary = (
        f"Zone '{zone['name']}' has risk level '{zone['risk']}' with "
        f"flood_risk={zone['flood_risk']}%, aqi={zone['aqi']}, "
        f"response_time={zone['response_time_min']}min, population={zone['population']}."
    )
    return await gemini_service.generate_action_plan(risk_summary, community_snapshot_text())
