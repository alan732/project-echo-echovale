"""Feature 35: Civilization Resilience, Crisis Detection, Emergency Allocation & Recovery."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.database.expansion_models import (
    CrisisRow, EcologyStateRow, InfrastructureNodeRow, ResilienceSnapshotRow, WarRecordRow,
)
from app.database.models import CharacterRelationshipRow, InventoryRow


def evaluate_resilience(sess: Session, timeline_id: str, sim_time_min: float) -> ResilienceSnapshotRow:
    food = sess.query(InventoryRow).filter_by(timeline_id=timeline_id, owner_type="world", resource_key="food").first()
    food_score = round(min(100.0, ((food.quantity / max(1.0, food.max_capacity)) * 160.0)) if food else 50.0, 1)

    nodes = sess.query(InfrastructureNodeRow).filter_by(timeline_id=timeline_id).all()
    infra_score = round(sum(n.condition_pct for n in nodes) / len(nodes), 1) if nodes else 75.0

    rels = sess.query(CharacterRelationshipRow).filter_by(timeline_id=timeline_id).all()
    social_score = round(sum(r.trust for r in rels) / len(rels), 1) if rels else 60.0

    ecos = sess.query(EcologyStateRow).filter_by(timeline_id=timeline_id).all()
    eco_score = round(sum(e.balance_index for e in ecos) / len(ecos), 1) if ecos else 75.0

    active_wars = sess.query(WarRecordRow).filter_by(timeline_id=timeline_id, status="active").count()
    overall = round(max(5.0, (food_score * 0.30 + infra_score * 0.25 + social_score * 0.25 + eco_score * 0.20) - active_wars * 15.0), 1)

    snap = ResilienceSnapshotRow(
        timeline_id=timeline_id, overall_score=overall, food_buffer_score=food_score,
        infra_score=infra_score, social_cohesion_score=social_score, ecology_score=eco_score,
        sim_time_min=sim_time_min,
    )
    sess.add(snap)

    # Detect genuine resource or infrastructure crises automatically
    if food_score < 28.0 and not sess.query(CrisisRow).filter_by(timeline_id=timeline_id, crisis_type="shortage", status="active").first():
        sess.add(CrisisRow(
            id=f"crs_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id, crisis_type="shortage",
            title="Critical Food Reserve Shortage", severity=0.82, status="active",
            emergency_plan="Activate Commons Pantry Reserve rationing and prioritize garden harvests.",
            started_sim_time=sim_time_min,
        ))
    if infra_score < 48.0 and not sess.query(CrisisRow).filter_by(timeline_id=timeline_id, crisis_type="infra_failure", status="active").first():
        sess.add(CrisisRow(
            id=f"crs_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id, crisis_type="infra_failure",
            title="Road & Bridge Degradation", severity=0.68, status="active",
            emergency_plan="Assign builders to emergency maintenance across bottlenecks.",
            started_sim_time=sim_time_min,
        ))
    sess.flush()
    return snap


def trigger_emergency_response(sess: Session, crisis_id: str, sim_time_min: float) -> CrisisRow:
    c = sess.get(CrisisRow, crisis_id)
    if not c:
        raise ValueError("Crisis not found")
    if c.crisis_type == "shortage":
        inv = sess.query(InventoryRow).filter_by(timeline_id=c.timeline_id, owner_type="world", resource_key="food").first()
        if inv:
            inv.quantity = round(min(inv.max_capacity, inv.quantity + 16.0), 1)
    elif c.crisis_type == "infra_failure":
        for n in sess.query(InfrastructureNodeRow).filter_by(timeline_id=c.timeline_id).all():
            n.condition_pct = min(100.0, round(n.condition_pct + 22.0, 1))
            n.status = "operational" if n.condition_pct >= 60 else "degraded"
    c.status = "resolved"
    c.resolved_sim_time = sim_time_min
    sess.flush()
    return c
