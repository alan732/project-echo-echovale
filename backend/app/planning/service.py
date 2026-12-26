"""Feature 27: Long-Term Multi-Step Planning Engine with dependencies & resource reservation."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.database.expansion_models import CharacterPlanRow, PlanStepRow
from app.database.models import BusinessRow, CharacterRow, InventoryRow

PLAN_TEMPLATES: dict[str, list[tuple[str, str, str | None, str | None, float]]] = {
    "establish_business": [
        ("identify_opportunity", "Survey demand and pick profitable good", None, None, 0.0),
        ("secure_location", "Inspect suitable plot near Marketplace or Workshop", "identify_opportunity", None, 0.0),
        ("earn_capital", "Save operating coin through trade or craft", "secure_location", "currency", 25.0),
        ("collect_materials", "Gather wood and building materials", "earn_capital", "wood", 10.0),
        ("launch_business", "Open business operations and register inventory", "collect_materials", None, 0.0),
    ],
    "build_sanctuary": [
        ("draft_design", "Sketch community shelter layout", None, None, 0.0),
        ("gather_stone", "Secure masonry stone blocks", "draft_design", "stone", 10.0),
        ("gather_wood", "Reserve seasoned timber beams", "gather_stone", "wood", 12.0),
        ("raise_structure", "Complete assembly and notify council", "gather_wood", None, 0.0),
    ],
    "community_expedition": [
        ("chart_route", "Verify brook pass and weather window", None, None, 0.0),
        ("pack_provisions", "Reserve food rations for expedition", "chart_route", "food", 8.0),
        ("survey_region", "Map resources in outer valley ridge", "pack_provisions", None, 0.0),
    ],
}


def create_plan(
    sess: Session,
    timeline_id: str,
    character: CharacterRow,
    goal_type: str = "establish_business",
    title: str | None = None,
    sim_time_min: float = 0.0,
) -> CharacterPlanRow:
    steps_def = PLAN_TEMPLATES.get(goal_type, PLAN_TEMPLATES["establish_business"])
    pid = f"pln_{uuid.uuid4().hex[:8]}"
    plan = CharacterPlanRow(
        id=pid, timeline_id=timeline_id, character_id=character.id,
        goal_type=goal_type,
        title=title or f"{character.name}: {goal_type.replace('_', ' ').title()}",
        priority=7, status="active", progress_pct=0.0,
        reserved_resources_json={},
        fallback_strategy="Pause step and negotiate supplies or seek partnership if resources run scarce.",
        created_sim_time=sim_time_min, updated_sim_time=sim_time_min,
    )
    sess.add(plan)
    sess.flush()
    for idx, (skey, desc, dep, rkey, rqty) in enumerate(steps_def, start=1):
        sess.add(PlanStepRow(
            plan_id=pid, step_order=idx, step_key=skey, description=desc,
            depends_on_key=dep, required_resource=rkey, required_qty=rqty,
            status="in_progress" if idx == 1 else "pending",
        ))
    sess.flush()
    return plan


def advance_plan_step(sess: Session, plan: CharacterPlanRow, sim_time_min: float) -> dict:
    """Advance the next eligible dependency-satisfied step; adapt cleanly if blocked by scarcity."""
    if plan.status not in ("active", "revised"):
        return {"plan_id": plan.id, "status": plan.status, "changed": False}
    steps = sess.query(PlanStepRow).filter_by(plan_id=plan.id).order_by(PlanStepRow.step_order.asc()).all()
    done_keys = {s.step_key for s in steps if s.status == "completed"}

    target = next((s for s in steps if s.status in ("in_progress", "pending", "blocked") and (s.depends_on_key is None or s.depends_on_key in done_keys)), None)
    if not target:
        plan.status = "completed"
        plan.progress_pct = 100.0
        plan.updated_sim_time = sim_time_min
        if plan.goal_type == "establish_business":
            ch = sess.get(CharacterRow, plan.character_id)
            if ch and not sess.query(BusinessRow).filter_by(timeline_id=plan.timeline_id, owner_character_id=ch.id).first():
                sess.add(BusinessRow(
                    id=f"biz_{uuid.uuid4().hex[:8]}", timeline_id=plan.timeline_id,
                    name=f"{ch.name.split()[0]}'s Venture", business_type="workshop",
                    owner_character_id=ch.id, location_id=ch.work_location, treasury=30.0,
                    produces_resource="building_materials", employees_json=[ch.id], suppliers_json=[],
                    created_sim_time=sim_time_min,
                ))
        sess.flush()
        return {"plan_id": plan.id, "status": "completed", "changed": True}

    # Check resource requirement
    if target.required_resource and target.required_qty > 0:
        if target.required_resource == "currency":
            ch = sess.get(CharacterRow, plan.character_id)
            if not ch or ch.currency < target.required_qty:
                target.status = "blocked"
                plan.revision_notes = f"Waiting for {target.required_qty} currency ({plan.fallback_strategy})"
                plan.status = "revised"
                plan.updated_sim_time = sim_time_min
                sess.flush()
                return {"plan_id": plan.id, "status": "blocked", "step": target.step_key, "changed": False}
            reserved = dict(plan.reserved_resources_json or {})
            reserved["currency"] = target.required_qty
            plan.reserved_resources_json = reserved
        else:
            inv = sess.query(InventoryRow).filter_by(timeline_id=plan.timeline_id, owner_type="world", resource_key=target.required_resource).first()
            if not inv or inv.quantity < target.required_qty:
                target.status = "blocked"
                plan.revision_notes = f"Waiting for {target.required_qty} {target.required_resource} ({plan.fallback_strategy})"
                plan.status = "revised"
                plan.updated_sim_time = sim_time_min
                sess.flush()
                return {"plan_id": plan.id, "status": "blocked", "step": target.step_key, "changed": False}
            reserved = dict(plan.reserved_resources_json or {})
            reserved[target.required_resource] = target.required_qty
            plan.reserved_resources_json = reserved

    target.status = "completed"
    target.completed_sim_time = sim_time_min
    completed_cnt = sum(1 for s in steps if s.status == "completed")
    plan.progress_pct = round((completed_cnt / max(1, len(steps))) * 100.0, 1)
    plan.status = "completed" if completed_cnt == len(steps) else "active"
    plan.updated_sim_time = sim_time_min

    next_step = next((s for s in steps if s.status == "pending"), None)
    if next_step:
        next_step.status = "in_progress"
    sess.flush()
    return {"plan_id": plan.id, "status": plan.status, "completed_step": target.step_key, "progress_pct": plan.progress_pct, "changed": True}
