"""Features 16 & 17: Aging, Life Stages, Family Trees & Preserved Legacy Records."""
from __future__ import annotations

from sqlalchemy.orm import Session
from app.database.models import (
    CharacterKnowledgeRow, CharacterLifeEventRow, CharacterRow, LegacyRecordRow,
)


def stage_for_age_years(years: float) -> str:
    if years < 12:
        return "child"
    if years < 20:
        return "youth"
    if years < 58:
        return "adult"
    if years < 82:
        return "elder"
    return "departed"


def advance_aging(sess: Session, timeline_id: str, days_elapsed: float, sim_time_min: float) -> list[str]:
    """Age residents continuously along sim time and preserve legacy records upon departure (never delete history!)."""
    if days_elapsed <= 0:
        return []
    messages: list[str] = []
    chars = sess.query(CharacterRow).filter_by(timeline_id=timeline_id, is_alive=True).all()
    for c in chars:
        c.age_days = round(c.age_days + days_elapsed, 2)
        years = c.age_days / 365.0
        new_stage = stage_for_age_years(years)
        if new_stage != c.life_stage:
            old_stage = c.life_stage
            c.life_stage = new_stage
            sess.add(CharacterLifeEventRow(
                timeline_id=timeline_id, character_id=c.id, sim_time_min=sim_time_min,
                event_type=f"stage_{new_stage}", summary=f"Transitioned from {old_stage} to {new_stage} at age {int(years)}.",
            ))
            messages.append(f"{c.name} entered {new_stage} life stage (age {int(years)}).")
            if new_stage == "departed":
                c.is_alive = False
                c.departed_sim_time = sim_time_min
                c.current_activity = "departed"
                c.activity_label = "Preserved in Echovale archive"
                knows = [k.knowledge_key for k in sess.query(CharacterKnowledgeRow).filter_by(character_id=c.id).all()]
                events = [e.summary for e in sess.query(CharacterLifeEventRow).filter_by(character_id=c.id).all()][-6:]
                sess.add(LegacyRecordRow(
                    timeline_id=timeline_id, character_id=c.id, character_name=c.name,
                    profession=c.profession, summary=f"Remembered across Echovale for service as {c.profession}.",
                    achievements_json=events, inherited_knowledge_json=knows, recorded_sim_time=sim_time_min,
                ))
    sess.flush()
    return messages
