"""Features 12, 15 & 25: Butterfly Effect Timeline Comparison, Parallel Universes & Causal Time Machine."""
from __future__ import annotations

from sqlalchemy.orm import Session
from app.database.models import (
    BuildingRow, BusinessRow, CausalLinkRow, CharacterRelationshipRow, CharacterRow,
    DiscoveryRow, InventoryRow, TimelineRow, WorldEventRow,
)


def compare_timelines(sess: Session, timeline_a_id: str, timeline_b_id: str) -> dict:
    """Compare two independent timelines side-by-side (economy, bonds, buildings, discoveries, events)."""
    def summarize(tid: str) -> dict:
        tl = sess.get(TimelineRow, tid)
        if not tl:
            raise ValueError(f"Timeline {tid} not found")
        chars = sess.query(CharacterRow).filter_by(timeline_id=tid).all()
        alive = [c for c in chars if c.is_alive]
        invs = {i.resource_key: i.quantity for i in sess.query(InventoryRow).filter_by(timeline_id=tid, owner_type="world").all()}
        rels = sess.query(CharacterRelationshipRow).filter_by(timeline_id=tid).all()
        avg_trust = round(sum(r.trust for r in rels) / len(rels), 1) if rels else 0.0
        avg_affinity = round(sum(r.affinity for r in rels) / len(rels), 1) if rels else 0.0
        rivals = sum(1 for r in rels if r.label == "rival")
        blds = sess.query(BuildingRow).filter_by(timeline_id=tid).all()
        bizs = sess.query(BusinessRow).filter_by(timeline_id=tid).all()
        discs = sess.query(DiscoveryRow).filter_by(timeline_id=tid).all()
        ev_count = sess.query(WorldEventRow).filter_by(timeline_id=tid).count()
        return {
            "timeline_id": tl.id,
            "name": tl.name,
            "sim_time_min": round(tl.sim_time_min, 1),
            "day": int(tl.sim_time_min // 1440) + 1,
            "season": tl.season,
            "weather": tl.weather,
            "state_hash": tl.state_hash[:12],
            "population_alive": len(alive),
            "population_total": len(chars),
            "resources": invs,
            "avg_trust": avg_trust,
            "avg_affinity": avg_affinity,
            "rivalries": rivals,
            "buildings_count": len(blds),
            "buildings": [b.name for b in blds],
            "businesses_count": len(bizs),
            "business_treasury": round(sum(b.treasury for b in bizs), 1),
            "discoveries_count": len(discs),
            "discoveries": [d.name for d in discs],
            "events_count": ev_count,
        }

    a = summarize(timeline_a_id)
    b = summarize(timeline_b_id)
    res_keys = sorted(set(a["resources"].keys()) | set(b["resources"].keys()))
    deltas = {
        "avg_trust_delta": round(b["avg_trust"] - a["avg_trust"], 1),
        "avg_affinity_delta": round(b["avg_affinity"] - a["avg_affinity"], 1),
        "buildings_delta": b["buildings_count"] - a["buildings_count"],
        "discoveries_delta": b["discoveries_count"] - a["discoveries_count"],
        "business_treasury_delta": round(b["business_treasury"] - a["business_treasury"], 1),
        "events_delta": b["events_count"] - a["events_count"],
        "resources_delta": {k: round(b["resources"].get(k, 0) - a["resources"].get(k, 0), 1) for k in res_keys},
    }
    return {"timeline_a": a, "timeline_b": b, "deltas": deltas}


def causal_graph(sess: Session, timeline_id: str, limit_events: int = 80) -> dict:
    """Feature 25: Causal Time Machine graph clearly separating recorded causes vs inferred/hypotheses."""
    links = sess.query(CausalLinkRow).filter_by(timeline_id=timeline_id).order_by(CausalLinkRow.id.desc()).limit(120).all()
    event_ids = set()
    for ln in links:
        event_ids.add(ln.cause_event_id)
        event_ids.add(ln.effect_event_id)
    recent_evs = sess.query(WorldEventRow).filter_by(timeline_id=timeline_id).order_by(WorldEventRow.seq.desc()).limit(limit_events).all()
    for ev in recent_evs:
        event_ids.add(ev.id)
    evs = sess.query(WorldEventRow).filter(WorldEventRow.id.in_(list(event_ids))).order_by(WorldEventRow.seq.asc()).all() if event_ids else []
    return {
        "nodes": [
            {
                "id": e.id, "seq": e.seq, "day": e.day, "event_type": e.event_type,
                "category": e.category, "title": e.title, "importance": e.importance, "source_mode": e.source_mode,
            }
            for e in evs
        ],
        "edges": [
            {
                "id": ln.id, "source": ln.cause_event_id, "target": ln.effect_event_id,
                "link_kind": ln.link_kind, "confidence": ln.confidence, "note": ln.note,
            }
            for ln in links
        ],
    }
