"""Append-only event sourcing recorder and causal link writer."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.database.models import CausalLinkRow, TimelineRow, WorldEventRow


def emit_event(
    sess: Session,
    tl: TimelineRow,
    *,
    event_type: str,
    category: str,
    title: str,
    details: str,
    source_entity_id: str | None = None,
    location_id: str | None = None,
    civilization_id: str | None = None,
    participants: list[str] | None = None,
    causation_event_id: str | None = None,
    causal_kind: str = "recorded_cause",
    causal_note: str = "",
    source_mode: str = "deterministic",
    importance: int = 5,
    payload: dict | None = None,
) -> WorldEventRow:
    seq = tl.next_event_seq
    tl.next_event_seq = seq + 1
    eid = f"ev_{uuid.uuid4().hex[:10]}"
    ev = WorldEventRow(
        id=eid,
        world_id=tl.world_id,
        timeline_id=tl.id,
        seq=seq,
        sim_tick=tl.sim_tick,
        sim_time_min=round(tl.sim_time_min, 2),
        day=int(tl.sim_time_min // 1440) + 1,
        event_type=event_type,
        category=category,
        title=title[:140],
        details=details[:500],
        source_entity_id=source_entity_id,
        location_id=location_id,
        civilization_id=civilization_id,
        participants_json=participants or [],
        causation_event_id=causation_event_id,
        source_mode=source_mode,
        importance=max(1, min(10, importance)),
        payload_json=payload or {},
    )
    sess.add(ev)
    sess.flush()

    if causation_event_id:
        sess.add(CausalLinkRow(
            timeline_id=tl.id,
            cause_event_id=causation_event_id,
            effect_event_id=eid,
            link_kind=causal_kind,
            confidence=1.0 if causal_kind in ("recorded_cause", "consequence") else 0.55,
            note=causal_note[:240] or f"{event_type} followed prior event",
        ))
    return ev
