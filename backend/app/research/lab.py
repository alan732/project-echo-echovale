"""Feature 22: Read-only Autonomous AI Research Lab analyzing recorded world history."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.database.models import (
    BusinessRow, CharacterEmotionRow, CharacterRelationshipRow, CharacterRow, DiscoveryRow,
    InventoryRow, ResearchHypothesisRow, ResearchReportRow, RumorRow, TimelineRow, TradeTransactionRow, WorldEventRow,
)


def generate_research_report(sess: Session, timeline_id: str, category: str = "overview") -> ResearchReportRow:
    """Strictly read-only analytical report citing actual recorded database rows & separating hypotheses."""
    tl = sess.get(TimelineRow, timeline_id)
    if not tl:
        raise ValueError(f"Timeline {timeline_id} not found")

    chars = sess.query(CharacterRow).filter_by(timeline_id=timeline_id, is_alive=True).all()
    invs = sess.query(InventoryRow).filter_by(timeline_id=timeline_id, owner_type="world").all()
    rels = sess.query(CharacterRelationshipRow).filter_by(timeline_id=timeline_id).all()
    txs = sess.query(TradeTransactionRow).filter_by(timeline_id=timeline_id).all()
    bizs = sess.query(BusinessRow).filter_by(timeline_id=timeline_id).all()
    rumors = sess.query(RumorRow).filter_by(timeline_id=timeline_id).all()
    discs = sess.query(DiscoveryRow).filter_by(timeline_id=timeline_id).all()
    ev_total = sess.query(WorldEventRow).filter_by(timeline_id=timeline_id).count()
    ems = [sess.get(CharacterEmotionRow, c.id) for c in chars]
    ems = [e for e in ems if e is not None]

    avg_happy = round(sum(e.happiness for e in ems) / len(ems), 1) if ems else 0.0
    avg_trust = round(sum(r.trust for r in rels) / len(rels), 1) if rels else 0.0
    rivals = sum(1 for r in rels if r.label == "rival")
    scarce = [i.resource_key for i in invs if i.resource_key != "currency" and i.quantity < i.max_capacity * 0.25]
    top_rumor = max(rumors, key=lambda r: r.spread_count) if rumors else None

    findings: list[dict] = [
        {"kind": "observation", "text": f"Active population is {len(chars)} across {ev_total} recorded append-only events (Day {int(tl.sim_time_min//1440)+1}, {tl.season})."},
        {"kind": "observation", "text": f"Mean happiness is {avg_happy}% while mean directional trust is {avg_trust}% ({rivals} rival edge(s))."},
        {"kind": "observation", "text": f"Economy recorded {len(txs)} atomic trades and {len(bizs)} operating businesses with {len(discs)} collective discovery record(s)."},
    ]
    if scarce:
        findings.append({"kind": "anomaly", "text": f"Scarcity alert: {', '.join(scarce)} below 25% storage capacity."})
    if top_rumor:
        findings.append({"kind": "observation", "text": f"Most circulated rumor ('{top_rumor.original_claim[:70]}') reached {top_rumor.spread_count} transmission(s)."})

    recs = [
        "Branch a comparison timeline and inject a 180-minute drought to measure granary resilience.",
        "Test whether high-honesty mentors reduce rumor distortion across repeated gatherings.",
    ]
    if scarce:
        recs.insert(0, f"Trigger a supply caravan or assign gathering focus to alleviate {', '.join(scarce)} scarcity.")

    report = ResearchReportRow(
        id=f"rep_{uuid.uuid4().hex[:8]}",
        timeline_id=timeline_id,
        category=category,
        title=f"Echovale {category.title()} Report — Day {int(tl.sim_time_min//1440)+1}",
        summary=f"Read-only snapshot analyzing {len(chars)} residents, {ev_total} events, {len(txs)} trades, and {len(discs)} discoveries.",
        findings_json=findings,
        evidence_refs_json=[{"timeline_id": timeline_id, "event_count": ev_total, "trade_count": len(txs), "scarce_resources": scarce}],
        recommendations_json=recs,
        created_sim_time=tl.sim_time_min,
    )
    sess.add(report)

    # Track one clearly labeled unverified hypothesis
    if scarce:
        sess.add(ResearchHypothesisRow(
            id=f"hyp_{uuid.uuid4().hex[:8]}",
            timeline_id=timeline_id,
            statement=f"Low {', '.join(scarce)} reserves correlate with rising resident frustration within 24 sim hours.",
            status="unverified", confidence=0.45, evidence_json=scarce,
        ))
    sess.flush()
    return report
