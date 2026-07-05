"""
The Digital Twin's "physics": deterministic formulas that turn a scenario
(rainfall %, hospital offline, road closure, staffing) into projected
community-health impact. This mirrors the frontend prototype's runSim()
logic exactly so the numbers won't jump when the real backend is wired in.

Kept deterministic (no LLM here) on purpose: the simulation must be
reproducible and auditable. Gemini's job is layered on top, in
reasoning_engine.py, to *narrate and explain* these numbers in plain
language — not to compute them. This separation is what makes the
"Explainable AI" claim defensible: the math is inspectable, the narration
is generated.
"""
from app.schemas import SimulationRequest, SimulationResponse, SimulationTimestep

BASELINE_HEALTH_SCORE = 78
BASELINE_RESPONSE_MIN = 11.4
BASELINE_UTILIZATION_PCT = 64


def run_simulation(req: SimulationRequest) -> SimulationResponse:
    rf = req.rainfall_increase_pct
    hd = req.hospital_offline
    rc = req.road_closure
    st = req.staffing_pct

    health_delta = (
        -round(rf * 0.18)
        - (9 if hd else 0)
        - (4 if rc else 0)
        + round((st - 100) * 0.06)
    )
    projected_health = max(20, min(96, BASELINE_HEALTH_SCORE + health_delta))

    response_delta = (rf * 0.045) + (4.1 if hd else 0) + (2.3 if rc else 0) - ((st - 100) * 0.02)
    projected_response = max(4.0, BASELINE_RESPONSE_MIN + response_delta)

    residents_at_risk = round((rf * 380) + (7200 if hd else 0) + (2100 if rc else 0))
    zones_critical = min(7, round(rf / 28) + (1 if hd else 0))
    utilization = min(99, round(BASELINE_UTILIZATION_PCT + rf * 0.3 + (15 if hd else 0) + (6 if rc else 0)))

    timeline = []
    for i, label in enumerate(["Now", "+1h", "+2h", "+3h", "+4h", "+5h", "+6h"]):
        baseline_pt = BASELINE_HEALTH_SCORE - i * 0.3
        projected_pt = max(20.0, BASELINE_HEALTH_SCORE + (health_delta * (i / 6)))
        timeline.append(SimulationTimestep(
            label=label,
            baseline_health_score=round(baseline_pt, 1),
            projected_health_score=round(projected_pt, 1),
        ))

    return SimulationResponse(
        projected_health_score=projected_health,
        baseline_health_score=BASELINE_HEALTH_SCORE,
        projected_response_time_min=round(projected_response, 1),
        residents_at_elevated_risk=residents_at_risk,
        zones_entering_critical=zones_critical,
        resource_utilization_pct=utilization,
        timeline=timeline,
        ai_narrative="",  # filled in by reasoning_engine before returning to the client
    )
