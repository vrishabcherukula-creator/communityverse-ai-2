from fastapi import APIRouter, HTTPException

from app.schemas import SimulationRequest, SimulationResponse
from app.services.reasoning_engine import run_scenario_and_explain

router = APIRouter(prefix="/api/simulate", tags=["simulate"])


@router.post("", response_model=SimulationResponse)
async def simulate(req: SimulationRequest):
    """Runs the deterministic Digital Twin model, then asks Gemini to narrate
    the result in plain language. See simulation_engine.py for why the math
    and the narration are kept separate."""
    try:
        return await run_scenario_and_explain(req)
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))
