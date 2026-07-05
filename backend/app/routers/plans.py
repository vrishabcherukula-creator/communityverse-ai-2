from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models_db import ActionPlan
from app.schemas import ActionPlanOut, ActionPlanDecision
from app.services.reasoning_engine import generate_plan_for_zone

router = APIRouter(prefix="/api/plans", tags=["plans"])


@router.get("", response_model=list[ActionPlanOut])
async def list_plans(db: AsyncSession = Depends(get_db), user: dict = Depends(get_current_user)):
    result = await db.execute(select(ActionPlan).order_by(ActionPlan.created_at.desc()))
    return result.scalars().all()


@router.post("/generate/{zone_id}", response_model=ActionPlanOut)
async def generate_plan(zone_id: str, db: AsyncSession = Depends(get_db),
                         user: dict = Depends(require_role("operator", "admin"))):
    """Calls Gemini to draft a new action plan for a zone, then persists it
    as 'pending' for human review — the AI never auto-executes anything."""
    try:
        raw = await generate_plan_for_zone(zone_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))

    reasoning_text = "\n".join(f"{s['step']}: {s['detail']}" for s in raw.get("reasoning_chain", []))
    plan = ActionPlan(
        title=raw["title"], zone_id=zone_id, status="pending",
        impact_summary=raw["impact_summary"], steps=raw["steps"],
        reasoning=reasoning_text, confidence=raw["confidence"],
    )
    db.add(plan)
    await db.commit()
    await db.refresh(plan)
    return plan


@router.post("/{plan_id}/decide", response_model=ActionPlanOut)
async def decide_plan(plan_id: int, decision: ActionPlanDecision, db: AsyncSession = Depends(get_db),
                       user: dict = Depends(require_role("operator", "admin"))):
    """Human-in-the-loop approval gate. This is the endpoint the 'Approve /
    Modify / Reject' buttons in the frontend call — no plan takes effect
    without hitting this route first."""
    plan = await db.get(ActionPlan, plan_id)
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    if decision.decision == "approve":
        plan.status = "approved"
    elif decision.decision == "reject":
        plan.status = "rejected"
    elif decision.decision == "modify":
        if decision.modified_steps:
            plan.steps = decision.modified_steps
        plan.status = "approved"

    plan.decided_by = user["email"]
    plan.decided_at = datetime.utcnow()
    await db.commit()
    await db.refresh(plan)
    return plan
