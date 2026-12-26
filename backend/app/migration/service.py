"""Feature 32: Migration & Population Dynamics with cultural & knowledge transfer."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.database.expansion_models import MigrationRecordRow
from app.database.models import CharacterKnowledgeRow, CharacterRow, CivilizationMemberRow, CivilizationRow


def migrate_character(
    sess: Session,
    *,
    timeline_id: str,
    character: CharacterRow,
    target_civ: CivilizationRow,
    reason: str,
    motivation_type: str = "opportunity",
    sim_time_min: float = 0.0,
) -> MigrationRecordRow:
    """Relocate a resident between settlements/civilizations transferring their knowledge & skills."""
    old_civ = character.civilization_id
    character.civilization_id = target_civ.id
    sess.query(CivilizationMemberRow).filter_by(character_id=character.id).delete()
    sess.add(CivilizationMemberRow(civilization_id=target_civ.id, character_id=character.id, role="migrant"))

    knows = [k.knowledge_key for k in sess.query(CharacterKnowledgeRow).filter_by(character_id=character.id).all()]
    rec = MigrationRecordRow(
        timeline_id=timeline_id, character_id=character.id, character_name=character.name,
        from_civ_id=old_civ, to_civ_id=target_civ.id, reason=reason[:200],
        motivation_type=motivation_type, knowledge_transferred=knows,
        integration_pct=45.0, sim_time_min=sim_time_min,
    )
    sess.add(rec)
    sess.flush()
    return rec
