"""Feature 26: Perception & Belief System — strict per-character epistemic boundaries & revisions."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.core.rng import DeterministicRNG
from app.database.expansion_models import CharacterBeliefRow, PerceptionObservationRow
from app.database.models import CharacterRelationshipRow, CharacterRow, CharacterTraitRow


def record_observation(
    sess: Session,
    *,
    timeline_id: str,
    observer: CharacterRow,
    raw_fact: str,
    topic_key: str,
    mode: str = "witnessed",  # witnessed|told|inferred|rumored
    source_event_id: str | None = None,
    subject_id: str | None = None,
    source_character_id: str | None = None,
    location_id: str | None = None,
    sim_time_min: float = 0.0,
    rng: DeterministicRNG | None = None,
) -> tuple[PerceptionObservationRow, CharacterBeliefRow]:
    """Record a personal observation and form/revise an epistemic belief based on traits & trust."""
    traits = sess.get(CharacterTraitRow, observer.id)
    reliability = 0.92 if mode == "witnessed" else (0.72 if mode == "told" else 0.45)

    if source_character_id and mode in ("told", "rumored"):
        rel = sess.query(CharacterRelationshipRow).filter_by(
            timeline_id=timeline_id, from_character_id=observer.id, to_character_id=source_character_id
        ).first()
        if rel:
            reliability = round(max(0.15, min(0.95, (rel.trust / 100.0) * (1.0 - rel.suspicion / 180.0))), 2)

    # Different residents can interpret the same event differently!
    misunderstood = False
    interpretation = raw_fact
    roll = rng.random() if rng else 0.5
    if mode != "witnessed" and roll > reliability + 0.15:
        misunderstood = True
        interpretation = f"Believes (possibly misread): {raw_fact}"
    elif traits and traits.risk_tolerance < 0.4 and any(k in raw_fact.lower() for k in ("dispute", "shortage", "storm", "smoke", "betray")):
        interpretation = f"Views with alarm: {raw_fact}"
    elif traits and traits.curiosity > 0.78:
        interpretation = f"Views as intriguing clue: {raw_fact}"
    elif traits and traits.empathy > 0.78:
        interpretation = f"Focuses on community impact of: {raw_fact}"

    obs = PerceptionObservationRow(
        id=f"obs_{uuid.uuid4().hex[:8]}",
        timeline_id=timeline_id, observer_id=observer.id,
        source_event_id=source_event_id, subject_id=subject_id, location_id=location_id,
        mode=mode, source_character_id=source_character_id,
        raw_fact=raw_fact[:260], interpretation=interpretation[:260],
        reliability=reliability, misunderstood=misunderstood, sim_time_min=sim_time_min,
    )
    sess.add(obs)
    sess.flush()

    epistemic = (
        "misunderstood" if misunderstood
        else ("witnessed" if mode == "witnessed" else ("suspected" if reliability < 0.55 else ("told" if mode == "told" else "uncertain")))
    )
    existing = sess.query(CharacterBeliefRow).filter_by(
        timeline_id=timeline_id, character_id=observer.id, topic_key=topic_key
    ).order_by(CharacterBeliefRow.updated_sim_time.desc()).first()

    if existing and existing.statement != interpretation:
        # Belief contradiction & revision!
        new_conf = round(reliability * 0.9, 2)
        if new_conf >= existing.confidence - 0.1:
            contradicts_id = existing.id
            existing.revision_count += 1
            belief = CharacterBeliefRow(
                id=f"blf_{uuid.uuid4().hex[:8]}",
                timeline_id=timeline_id, character_id=observer.id, topic_key=topic_key,
                subject_id=subject_id, statement=interpretation[:260],
                epistemic_status="believed" if new_conf >= 0.7 else epistemic,
                confidence=new_conf, provenance_obs_id=obs.id,
                contradicts_belief_id=contradicts_id, revision_count=existing.revision_count,
                updated_sim_time=sim_time_min,
            )
            sess.add(belief)
            sess.flush()
            return obs, belief
        else:
            existing.confidence = round(max(0.15, existing.confidence - 0.08), 2)
            sess.flush()
            return obs, existing

    if existing:
        existing.confidence = round(min(1.0, existing.confidence + 0.08), 2)
        existing.updated_sim_time = sim_time_min
        sess.flush()
        return obs, existing

    belief = CharacterBeliefRow(
        id=f"blf_{uuid.uuid4().hex[:8]}",
        timeline_id=timeline_id, character_id=observer.id, topic_key=topic_key,
        subject_id=subject_id, statement=interpretation[:260],
        epistemic_status=epistemic, confidence=round(reliability, 2),
        provenance_obs_id=obs.id, updated_sim_time=sim_time_min,
    )
    sess.add(belief)
    sess.flush()
    return obs, belief


def character_beliefs_for(sess: Session, timeline_id: str, character_id: str, limit: int = 20) -> list[dict]:
    rows = (
        sess.query(CharacterBeliefRow)
        .filter_by(timeline_id=timeline_id, character_id=character_id)
        .order_by(CharacterBeliefRow.updated_sim_time.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": b.id, "topic_key": b.topic_key, "statement": b.statement,
            "epistemic_status": b.epistemic_status, "confidence": b.confidence,
            "contradicts_belief_id": b.contradicts_belief_id, "revision_count": b.revision_count,
            "updated_sim_time": b.updated_sim_time,
        }
        for b in rows
    ]
