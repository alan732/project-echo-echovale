"""Feature 03: Structured Memory Evolution, Decay, Reinforcement, Confidence & Summarization."""
from __future__ import annotations

import math
from sqlalchemy.orm import Session

from app.database.models import CharacterMemoryRow, MemorySummaryRow


def record_memory(
    sess: Session,
    *,
    timeline_id: str,
    character_id: str,
    sim_time_min: float,
    event_type: str,
    summary: str,
    importance: int = 5,
    emotional_significance: float = 0.0,
    confidence: float = 0.9,
    source_event_id: str | None = None,
    participants: list[str] | None = None,
    related_character_id: str | None = None,
    related_location_id: str | None = None,
) -> CharacterMemoryRow:
    """Create a structured memory or reinforce a very similar recent memory."""
    # Reinforce duplicate/recurring memory summaries instead of bloating DB
    existing = (
        sess.query(CharacterMemoryRow)
        .filter_by(timeline_id=timeline_id, character_id=character_id, event_type=event_type)
        .order_by(CharacterMemoryRow.id.desc())
        .limit(12)
        .all()
    )
    for m in existing:
        if m.summary.lower() == summary.lower() and abs(sim_time_min - m.created_sim_time) < 720:
            m.memory_strength = min(1.0, round(m.memory_strength + 0.18, 3))
            m.confidence = min(1.0, round(m.confidence + 0.06, 3))
            m.recall_count += 1
            m.last_recall_sim_time = sim_time_min
            sess.flush()
            return m

    mem = CharacterMemoryRow(
        timeline_id=timeline_id,
        character_id=character_id,
        source_event_id=source_event_id,
        event_type=event_type,
        summary=summary[:280],
        participants_json=participants or [character_id],
        related_character_id=related_character_id,
        related_location_id=related_location_id,
        importance=max(1, min(10, int(importance))),
        emotional_significance=max(-1.0, min(1.0, float(emotional_significance))),
        confidence=max(0.05, min(1.0, float(confidence))),
        memory_strength=1.0,
        recall_count=0,
        created_sim_time=sim_time_min,
        last_recall_sim_time=sim_time_min,
    )
    sess.add(mem)
    sess.flush()

    total = sess.query(CharacterMemoryRow).filter_by(character_id=character_id).count()
    existing_sum = sess.get(MemorySummaryRow, character_id)
    if not existing_sum or importance >= 7 or event_type == "promise" or (total - existing_sum.memory_count_at_update) >= 5:
        refresh_summary(sess, character_id, sim_time_min, total)
    return mem


def apply_memory_decay(sess: Session, timeline_id: str, sim_time_min: float, hours_elapsed: float) -> None:
    """Important memories fade very slowly; mundane observations fade noticeably over days."""
    if hours_elapsed <= 0:
        return
    mems = sess.query(CharacterMemoryRow).filter(
        CharacterMemoryRow.timeline_id == timeline_id,
        CharacterMemoryRow.memory_strength > 0.06,
    ).all()
    for m in mems:
        # Decay factor inversely proportional to importance & recall reinforcement
        half_life_hours = 24.0 + m.importance * 36.0 + m.recall_count * 18.0
        decay = math.exp(-hours_elapsed / half_life_hours)
        m.memory_strength = max(0.05, round(m.memory_strength * decay, 4))


def retrieve_memories(
    sess: Session,
    character_id: str,
    sim_time_min: float,
    *,
    related_character_id: str | None = None,
    event_type: str | None = None,
    limit: int = 10,
    reinforce: bool = False,
) -> list[dict]:
    rows = (
        sess.query(CharacterMemoryRow)
        .filter_by(character_id=character_id)
        .order_by(CharacterMemoryRow.created_sim_time.desc())
        .limit(80)
        .all()
    )
    scored: list[tuple[float, CharacterMemoryRow]] = []
    for m in rows:
        age_h = max(0.0, (sim_time_min - m.created_sim_time) / 60.0)
        recency = math.exp(-age_h / 48.0)
        score = 0.32 * (m.importance / 10.0) + 0.28 * m.memory_strength + 0.22 * recency + 0.10 * m.confidence
        if related_character_id and (m.related_character_id == related_character_id or related_character_id in (m.participants_json or [])):
            score += 0.42
        if event_type and m.event_type == event_type:
            score += 0.24
        if m.event_type == "promise" and not m.resolved:
            score += 0.18
        scored.append((score, m))

    scored.sort(key=lambda x: x[0], reverse=True)
    out = []
    for sc, m in scored[:limit]:
        if reinforce:
            m.recall_count += 1
            m.last_recall_sim_time = sim_time_min
            m.memory_strength = min(1.0, round(m.memory_strength + 0.05, 3))
        out.append({
            "id": m.id,
            "event_type": m.event_type,
            "summary": m.summary,
            "source_event_id": m.source_event_id,
            "participants": m.participants_json,
            "related_character_id": m.related_character_id,
            "related_location_id": m.related_location_id,
            "importance": m.importance,
            "emotional_significance": m.emotional_significance,
            "confidence": m.confidence,
            "memory_strength": m.memory_strength,
            "recall_count": m.recall_count,
            "created_sim_time": m.created_sim_time,
            "last_recall_sim_time": m.last_recall_sim_time,
            "score": round(sc, 3),
        })
    return out


def refresh_summary(sess: Session, character_id: str, sim_time_min: float, total: int) -> MemorySummaryRow:
    recent = (
        sess.query(CharacterMemoryRow)
        .filter_by(character_id=character_id)
        .order_by(CharacterMemoryRow.importance.desc(), CharacterMemoryRow.created_sim_time.desc())
        .limit(20)
        .all()
    )
    promises = [m.summary for m in recent if m.event_type == "promise" and not m.resolved][:4]
    pos = sum(1 for m in recent if m.emotional_significance > 0.2)
    neg = sum(1 for m in recent if m.emotional_significance < -0.2)
    tone = "warm" if pos >= neg + 2 else ("tense" if neg > pos else "balanced")
    highlights = " ".join(m.summary for m in recent[:3])
    text = f"Outlook: {tone} ({total} stored). {highlights}"[:480]

    row = sess.get(MemorySummaryRow, character_id)
    if not row:
        row = MemorySummaryRow(character_id=character_id, summary_text=text, key_promises_json=promises, updated_sim_time=sim_time_min, memory_count_at_update=total)
        sess.add(row)
    else:
        row.summary_text = text
        row.key_promises_json = promises
        row.updated_sim_time = sim_time_min
        row.memory_count_at_update = total
    sess.flush()
    return row
