"""Feature 45: Dynamic Story Director — non-overriding plausible narrative event coordinator."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.database.expansion_models import (
    FactionRow, GovernanceProfileRow, PersonalConflictRow, StoryDirectorEventRow,
)
from app.database.models import CharacterRelationshipRow, DiplomacyRow, InventoryRow


def evaluate_story_opportunities(sess: Session, timeline_id: str, sim_time_min: float) -> list[StoryDirectorEventRow]:
    """Scan REAL simulation state to suggest plausible dramatic beats (never mutates world directly!)."""
    existing_patterns = {
        s.trigger_pattern for s in sess.query(StoryDirectorEventRow).filter_by(timeline_id=timeline_id, status="suggested").all()
    }
    created: list[StoryDirectorEventRow] = []

    # Pattern 1: Brewing rivalry reaching boiling point
    rivalry = sess.query(CharacterRelationshipRow).filter_by(timeline_id=timeline_id, label="rival").first()
    if rivalry and "rivalry_boiling" not in existing_patterns:
        created.append(StoryDirectorEventRow(
            id=f"std_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id,
            trigger_pattern="rivalry_boiling", title="Rivalry Approaches a Breaking Point",
            rationale=f"High suspicion ({rivalry.suspicion}) and low affinity ({rivalry.affinity}) detected between residents.",
            proposed_action_json={"kind": "mediation_or_dispute", "from_id": rivalry.from_character_id, "to_id": rivalry.to_character_id},
            status="suggested", created_sim_time=sim_time_min,
        ))

    # Pattern 2: Food scarcity pressure
    food = sess.query(InventoryRow).filter_by(timeline_id=timeline_id, owner_type="world", resource_key="food").first()
    if food and food.quantity < food.max_capacity * 0.35 and "shortage_pressure" not in existing_patterns:
        created.append(StoryDirectorEventRow(
            id=f"std_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id,
            trigger_pattern="shortage_pressure", title="Pantry Tension Threatens Harmony",
            rationale=f"Food stock dropped to {food.quantity}/{int(food.max_capacity)} crates; rationing debate likely.",
            proposed_action_json={"kind": "ration_proposal"},
            status="suggested", created_sim_time=sim_time_min,
        ))

    # Pattern 3: Faction competition
    facs = sess.query(FactionRow).filter_by(timeline_id=timeline_id, active=True).all()
    if len(facs) >= 2 and "faction_competition" not in existing_patterns:
        created.append(StoryDirectorEventRow(
            id=f"std_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id,
            trigger_pattern="faction_competition", title="Competing Visions for Echovale",
            rationale=f"{facs[0].name} ({facs[0].influence}%) and {facs[1].name} ({facs[1].influence}%) vie for civic influence.",
            proposed_action_json={"kind": "council_debate", "factions": [facs[0].name, facs[1].name]},
            status="suggested", created_sim_time=sim_time_min,
        ))

    # Pattern 4: Diplomatic friction
    dip = sess.query(DiplomacyRow).filter_by(timeline_id=timeline_id).first()
    if dip and dip.trust < 55 and "treaty_strain" not in existing_patterns:
        created.append(StoryDirectorEventRow(
            id=f"std_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id,
            trigger_pattern="treaty_strain", title="Sunstone Trade Pact Under Strain",
            rationale=f"Inter-civilization trust slipped to {dip.trust}; peace conference or border dispute possible.",
            proposed_action_json={"kind": "diplomatic_summit"},
            status="suggested", created_sim_time=sim_time_min,
        ))

    for ev in created:
        sess.add(ev)
    sess.flush()
    return created
