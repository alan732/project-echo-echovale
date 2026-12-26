"""Feature 08: 9-stage Autonomous Construction Lifecycle."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.database.models import (
    BuildingRow, CharacterRow, ConstructionMaterialRow, ConstructionProjectRow, InventoryRow,
)
from app.simulation.world_data import BUILDING_CATALOGUE


def propose_project(
    sess: Session,
    timeline_id: str,
    building_type: str,
    proposer: CharacterRow | None,
    reason: str,
    sim_time_min: float,
) -> ConstructionProjectRow:
    spec = BUILDING_CATALOGUE.get(building_type)
    if not spec:
        raise ValueError(f"Unknown building type '{building_type}'")

    # Prevent duplicate active project of same type
    existing = sess.query(ConstructionProjectRow).filter_by(timeline_id=timeline_id, building_type=building_type).filter(
        ConstructionProjectRow.stage.in_(["proposed", "validated", "allocated", "building"])
    ).first()
    if existing:
        return existing

    pid = f"prj_{uuid.uuid4().hex[:8]}"
    proj = ConstructionProjectRow(
        id=pid, timeline_id=timeline_id, building_type=building_type,
        name=spec["name"], location_id=spec["location_id"],
        proposer_id=proposer.id if proposer else None,
        stage="proposed", reason=reason[:260], progress_pct=0.0,
        assigned_workers_json=[proposer.id] if proposer else [],
        pos_x=spec["pos_x"], pos_z=spec["pos_z"], started_sim_time=sim_time_min,
    )
    sess.add(proj)
    sess.flush()

    for rkey, qty in spec["materials"].items():
        sess.add(ConstructionMaterialRow(project_id=pid, resource_key=rkey, required_qty=float(qty), allocated_qty=0.0))
    sess.flush()
    return proj


def advance_construction(sess: Session, timeline_id: str, sim_time_min: float, work_increment_pct: float = 0.0) -> list[ConstructionProjectRow]:
    """Validate materials, allocate atomically, assign workers, track progress, and complete buildings."""
    projects = sess.query(ConstructionProjectRow).filter_by(timeline_id=timeline_id).filter(
        ConstructionProjectRow.stage.in_(["proposed", "validated", "allocated", "building"])
    ).all()
    completed: list[ConstructionProjectRow] = []

    for proj in projects:
        mats = sess.query(ConstructionMaterialRow).filter_by(project_id=proj.id).all()
        if proj.stage == "proposed":
            proj.stage = "validated"
        if proj.stage == "validated":
            # Check & atomically allocate required resources from world stock
            can_allocate = True
            for m in mats:
                inv = sess.query(InventoryRow).filter_by(timeline_id=timeline_id, owner_type="world", resource_key=m.resource_key).first()
                if not inv or inv.quantity < (m.required_qty - m.allocated_qty):
                    can_allocate = False
                    break
            if can_allocate:
                for m in mats:
                    needed = m.required_qty - m.allocated_qty
                    inv = sess.query(InventoryRow).filter_by(timeline_id=timeline_id, owner_type="world", resource_key=m.resource_key).first()
                    if inv and needed > 0:
                        inv.quantity = round(inv.quantity - needed, 2)
                        m.allocated_qty = m.required_qty
                proj.stage = "allocated"
        if proj.stage == "allocated":
            builders = sess.query(CharacterRow).filter_by(timeline_id=timeline_id, is_alive=True).all()
            assigned = [c.id for c in builders if c.profession in ("Builder", "Craftsman", "Inventor")][:3]
            proj.assigned_workers_json = assigned or [builders[0].id] if builders else []
            proj.stage = "building"
        if proj.stage == "building" and work_increment_pct > 0:
            proj.progress_pct = min(100.0, round(proj.progress_pct + work_increment_pct, 1))
            if proj.progress_pct >= 100.0:
                proj.stage = "completed"
                proj.completed_sim_time = sim_time_min
                sess.add(BuildingRow(
                    id=f"bld_{uuid.uuid4().hex[:8]}",
                    timeline_id=timeline_id, project_id=proj.id,
                    building_type=proj.building_type, name=proj.name,
                    location_id=proj.location_id, owner_id=proj.proposer_id,
                    pos_x=proj.pos_x, pos_z=proj.pos_z, built_sim_time=sim_time_min,
                    historical_note=f"Completed via autonomous construction: {proj.reason}",
                ))
                completed.append(proj)
    sess.flush()
    return completed
