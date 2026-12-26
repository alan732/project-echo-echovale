"""Features 37, 38, 39, 41 & Balancing Presets: Personal Conflicts, Factions, Warfare & Consequences."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.conflict.emotions import trigger_emotion
from app.core.rng import DeterministicRNG
from app.database.expansion_models import (
    BattleRecordRow, CharacterCombatStatsRow, CharacterInjuryRow, CombatEncounterRow,
    FactionMemberRow, FactionRelationshipRow, FactionRow, MemorialRow, MilitaryCampaignRow,
    MilitaryOrganizationRow, MilitaryUnitRow, PersonalConflictRow, WarRecordRow,
)
from app.database.models import (
    CharacterRelationshipRow, CharacterRow, CivilizationRow, DiplomacyRow, InventoryRow, WorldRuleRow,
)
from app.memories.service import record_memory
from app.social.service import update_relationship

CONFLICT_PRESETS: dict[str, dict[str, float]] = {
    "PEACEFUL": {"personal_freq": 0.15, "lethality": 0.05, "war_likelihood": 0.05, "faction_activity": 0.3, "instability": 0.2, "emotional_intensity": 0.7, "peace_prob": 0.85, "story_activity": 0.4},
    "BALANCED": {"personal_freq": 0.45, "lethality": 0.15, "war_likelihood": 0.25, "faction_activity": 0.6, "instability": 0.45, "emotional_intensity": 1.0, "peace_prob": 0.58, "story_activity": 0.65},
    "CHAOTIC": {"personal_freq": 0.85, "lethality": 0.38, "war_likelihood": 0.65, "faction_activity": 0.92, "instability": 0.85, "emotional_intensity": 1.35, "peace_prob": 0.28, "story_activity": 0.9},
}

STAGES = ("disagreement", "verbal_argument", "insults", "intimidation", "confrontation", "combat", "injury", "surrender")


def get_conflict_config(sess: Session, timeline_id: str) -> dict:
    rule = sess.query(WorldRuleRow).filter_by(timeline_id=timeline_id, rule_key="conflict_preset").first()
    preset = (rule.value_json.get("preset") if rule and rule.value_json else "BALANCED").upper()
    if preset not in CONFLICT_PRESETS:
        preset = "BALANCED"
    return {"preset": preset, **CONFLICT_PRESETS[preset]}


def set_conflict_preset(sess: Session, timeline_id: str, preset: str) -> dict:
    p = preset.upper()
    if p not in CONFLICT_PRESETS:
        raise ValueError("Preset must be PEACEFUL, BALANCED, or CHAOTIC")
    rule = sess.query(WorldRuleRow).filter_by(timeline_id=timeline_id, rule_key="conflict_preset").first()
    if not rule:
        rule = WorldRuleRow(timeline_id=timeline_id, rule_key="conflict_preset", value_json={"preset": p}, description="Global conflict simulation balancing preset.")
        sess.add(rule)
    else:
        rule.value_json = {"preset": p}
    sess.flush()
    return {"preset": p, **CONFLICT_PRESETS[p]}


def ensure_conflict_foundations(sess: Session, timeline_id: str) -> None:
    chars = sess.query(CharacterRow).filter_by(timeline_id=timeline_id).all()
    for c in chars:
        if not sess.get(CharacterCombatStatsRow, c.id):
            base_str = 68.0 if c.profession in ("Craftsman", "Builder", "Gatherer") else 46.0
            base_agi = 66.0 if c.profession in ("Gatherer", "Merchant") else 50.0
            sess.add(CharacterCombatStatsRow(character_id=c.id, strength=base_str, agility=base_agi, stamina=64.0, combat_exp=12.0 if c.profession == "Gatherer" else 6.0))

    # Factions (2 initial competing visions in Echovale)
    if not sess.query(FactionRow).filter_by(timeline_id=timeline_id).first() and chars:
        civ = sess.query(CivilizationRow).filter_by(timeline_id=timeline_id, civ_key="echovale").first()
        elias = next((c for c in chars if c.char_key == "elias"), chars[0])
        mira = next((c for c in chars if c.char_key == "mira"), chars[min(1, len(chars) - 1)])
        f_stew = FactionRow(id=f"fac_{timeline_id}_stew", timeline_id=timeline_id, civilization_id=civ.id if civ else None, name="Hearth Stewards", ideology="stewardship", leader_id=elias.id, influence=54.0, grievance="Protect craft quality and pantry reserves over rushed exports.")
        f_trade = FactionRow(id=f"fac_{timeline_id}_trd", timeline_id=timeline_id, civilization_id=civ.id if civ else None, name="Valley Trade Guild", ideology="expansion", leader_id=mira.id, influence=46.0, grievance="Open broader caravans and accelerate production for prosperity.")
        sess.add_all([f_stew, f_trade])
        sess.flush()
        for c in chars:
            fac_id = f_stew.id if c.char_key in ("elias", "rowan", "aria", "lyra") else f_trade.id
            role = "leader" if c.id in (elias.id, mira.id) else "member"
            sess.add(FactionMemberRow(faction_id=fac_id, character_id=c.id, role=role, loyalty=72.0))
        sess.add(FactionRelationshipRow(timeline_id=timeline_id, faction_a_id=f_stew.id, faction_b_id=f_trade.id, stance="rival", tension=38.0))

    # Military Organizations (abstracted wardens & militia for both civilizations)
    civs = sess.query(CivilizationRow).filter_by(timeline_id=timeline_id).all()
    for civ in civs:
        if not sess.query(MilitaryOrganizationRow).filter_by(civilization_id=civ.id).first():
            org = MilitaryOrganizationRow(id=f"mil_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id, civilization_id=civ.id, name=f"{civ.name} Wardens", readiness=58.0, morale=74.0, supply_level=78.0)
            sess.add(org)
            sess.flush()
            sess.add(MilitaryUnitRow(id=f"unt_{uuid.uuid4().hex[:8]}", org_id=org.id, unit_role="warden", strength=52.0, headcount=14, morale=74.0))
            sess.add(MilitaryUnitRow(id=f"unt_{uuid.uuid4().hex[:8]}", org_id=org.id, unit_role="scout", strength=38.0, headcount=8, morale=78.0))
    sess.flush()


# ---------- Feature 37: Contextual Personal Conflicts & Non-Graphic Combat ----------

def initiate_or_escalate_conflict(
    sess: Session,
    timeline_id: str,
    initiator: CharacterRow,
    target: CharacterRow,
    cause: str,
    sim_time_min: float,
    rng: DeterministicRNG,
    force_stage: str | None = None,
) -> PersonalConflictRow:
    """Escalate disagreement through contextual non-graphic stages & record real emotional/physical effects."""
    existing = sess.query(PersonalConflictRow).filter_by(timeline_id=timeline_id, initiator_id=initiator.id, target_id=target.id, outcome="active").first()
    if not existing:
        existing = PersonalConflictRow(
            id=f"cnf_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id,
            initiator_id=initiator.id, target_id=target.id, cause=cause[:200],
            stage=force_stage or "disagreement", severity=0.35, outcome="active",
            started_sim_time=sim_time_min, updated_sim_time=sim_time_min,
        )
        sess.add(existing)
        sess.flush()
    else:
        cur_idx = STAGES.index(existing.stage) if existing.stage in STAGES else 0
        existing.stage = force_stage or STAGES[min(len(STAGES) - 1, cur_idx + 1)]
        existing.severity = round(min(1.0, existing.severity + 0.16), 2)
        existing.updated_sim_time = sim_time_min

    # Cause-driven emotional & relationship ripple!
    trigger_emotion(sess, timeline_id=timeline_id, character_id=initiator.id, emotion="anger", delta=16.0, cause=cause, sim_time_min=sim_time_min)
    trigger_emotion(sess, timeline_id=timeline_id, character_id=target.id, emotion="resentment", delta=14.0, cause=f"Conflict with {initiator.name}: {cause}", sim_time_min=sim_time_min)
    update_relationship(sess, timeline_id, initiator.id, target.id, sim_time_min, f"Conflict ({existing.stage}): {cause}", trust_d=-9.0, affinity_d=-10.0, respect_d=-6.0, suspicion_d=14.0)
    record_memory(sess, timeline_id=timeline_id, character_id=initiator.id, sim_time_min=sim_time_min, event_type="unpleasant_interaction", summary=f"Clashed with {target.name} ({existing.stage}) over: {cause}", related_character_id=target.id, importance=7, emotional_significance=-0.7)
    record_memory(sess, timeline_id=timeline_id, character_id=target.id, sim_time_min=sim_time_min, event_type="unpleasant_interaction", summary=f"Disputed with {initiator.name} ({existing.stage}) over: {cause}", related_character_id=initiator.id, importance=7, emotional_significance=-0.7)

    if existing.stage in ("combat", "injury"):
        resolve_combat_encounter(sess, timeline_id, existing, initiator, target, sim_time_min, rng)

    sess.flush()
    return existing


def resolve_combat_encounter(
    sess: Session, timeline_id: str, conflict: PersonalConflictRow,
    a: CharacterRow, b: CharacterRow, sim_time_min: float, rng: DeterministicRNG,
) -> CombatEncounterRow:
    """Non-graphic abstracted combat resolution based on stats, stamina & injury."""
    ensure_conflict_foundations(sess, timeline_id)
    sa = sess.get(CharacterCombatStatsRow, a.id)
    sb = sess.get(CharacterCombatStatsRow, b.id)
    score_a = ((sa.strength * 0.45 + sa.agility * 0.35 + sa.combat_exp * 0.2) if sa else 50.0) + rng.uniform(-12, 12)
    score_b = ((sb.strength * 0.45 + sb.agility * 0.35 + sb.combat_exp * 0.2) if sb else 50.0) + rng.uniform(-12, 12)
    winner, loser = (a, b) if score_a >= score_b else (b, a)
    loser_stats = sb if winner.id == a.id else sa

    if loser_stats:
        loser_stats.physical_condition = round(max(25.0, loser_stats.physical_condition - 28.0), 1)
    sess.add(CharacterInjuryRow(
        timeline_id=timeline_id, character_id=loser.id,
        injury_type="sprained_arm", severity=0.45, recovery_remaining_hours=36.0,
        cause=f"Non-graphic confrontation with {winner.name} over {conflict.cause}", sim_time_min=sim_time_min,
    ))
    enc = CombatEncounterRow(
        id=f"cmb_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id, conflict_id=conflict.id,
        fighter_a_id=a.id, fighter_b_id=b.id, winner_id=winner.id, resolution="surrender",
        summary=f"{winner.name} prevailed in a tense confrontation; {loser.name} yielded with minor injuries.",
        sim_time_min=sim_time_min,
    )
    sess.add(enc)
    conflict.stage = "surrender"
    conflict.outcome = "resolved_by_confrontation"
    trigger_emotion(sess, timeline_id=timeline_id, character_id=loser.id, emotion="shame", delta=18.0, cause=f"Yielded to {winner.name}", sim_time_min=sim_time_min)
    trigger_emotion(sess, timeline_id=timeline_id, character_id=winner.id, emotion="pride", delta=14.0, cause=f"Stood ground against {loser.name}", sim_time_min=sim_time_min)
    sess.flush()
    return enc


# ---------- Feature 38: Factions & Leadership Challenges ----------

def challenge_faction_leadership(sess: Session, timeline_id: str, faction_id: str, challenger: CharacterRow, sim_time_min: float) -> dict:
    fac = sess.get(FactionRow, faction_id)
    if not fac:
        raise ValueError("Faction not found")
    old_leader = fac.leader_id
    fac.leader_id = challenger.id
    fac.influence = round(min(100.0, fac.influence + 6.0), 1)
    for m in sess.query(FactionMemberRow).filter_by(faction_id=fac.id).all():
        if m.character_id == challenger.id:
            m.role = "leader"
            m.loyalty = 90.0
        elif m.character_id == old_leader:
            m.role = "member"
            m.loyalty = round(max(15.0, m.loyalty - 30.0), 1)
            trigger_emotion(sess, timeline_id=timeline_id, character_id=m.character_id, emotion="anger", delta=20.0, cause=f"Ousted as leader of {fac.name} by {challenger.name}", sim_time_min=sim_time_min)
    sess.flush()
    return {"faction": fac.name, "new_leader": challenger.name, "old_leader_id": old_leader}


# ---------- Feature 39 & 41: Autonomous Warfare, Battles, Consequences & Peace ----------

def declare_war(sess: Session, timeline_id: str, aggressor_civ_id: str, defender_civ_id: str, cause: str, sim_time_min: float) -> WarRecordRow:
    ensure_conflict_foundations(sess, timeline_id)
    war = WarRecordRow(
        id=f"war_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id,
        aggressor_civ_id=aggressor_civ_id, defender_civ_id=defender_civ_id,
        cause=cause[:220], status="active", started_sim_time=sim_time_min,
    )
    sess.add(war)
    sess.flush()
    sess.add(MilitaryCampaignRow(id=f"cmp_{uuid.uuid4().hex[:8]}", war_id=war.id, civ_id=aggressor_civ_id, objective="Secure border trade ridge"))
    dip = sess.query(DiplomacyRow).filter_by(timeline_id=timeline_id).first()
    if dip:
        dip.stance = "war"
        dip.trade_agreement = False
        dip.trust = round(max(0.0, dip.trust - 35.0), 1)
        dip.last_event_summary = f"Hostilities erupted: {cause}"
    sess.flush()
    return war


def resolve_battle(sess: Session, war: WarRecordRow, weather: str, sim_time_min: float, rng: DeterministicRNG) -> BattleRecordRow:
    """Abstracted non-graphic battle affecting morale, supply, economy & exhaustion."""
    org_a = sess.query(MilitaryOrganizationRow).filter_by(civilization_id=war.aggressor_civ_id).first()
    org_b = sess.query(MilitaryOrganizationRow).filter_by(civilization_id=war.defender_civ_id).first()
    str_a = (org_a.readiness * 0.5 + org_a.morale * 0.3 + org_a.supply_level * 0.2) if org_a else 55.0
    str_b = (org_b.readiness * 0.5 + org_b.morale * 0.3 + org_b.supply_level * 0.2) if org_b else 55.0
    weather_pen = -8.0 if weather in ("storm", "rain") else 0.0
    score_a = str_a + weather_pen + rng.uniform(-10, 10)
    score_b = str_b + rng.uniform(-10, 10)
    victor = war.aggressor_civ_id if score_a >= score_b else war.defender_civ_id

    war.aggressor_exhaustion = round(min(100.0, war.aggressor_exhaustion + (14 if victor != war.aggressor_civ_id else 8)), 1)
    war.defender_exhaustion = round(min(100.0, war.defender_exhaustion + (14 if victor != war.defender_civ_id else 8)), 1)

    # Real economic & food consequences!
    food = sess.query(InventoryRow).filter_by(timeline_id=war.timeline_id, owner_type="world", resource_key="food").first()
    if food:
        food.quantity = round(max(5.0, food.quantity - 8.0), 1)
    curr = sess.query(InventoryRow).filter_by(timeline_id=war.timeline_id, owner_type="world", resource_key="currency").first()
    if curr:
        curr.quantity = round(max(0.0, curr.quantity - 12.0), 1)

    battle = BattleRecordRow(
        id=f"btl_{uuid.uuid4().hex[:8]}", war_id=war.id, timeline_id=war.timeline_id,
        region_name="Sunstone Border Pass", terrain="highland_pass", weather=weather,
        victor_civ_id=victor, supply_impact=8.0,
        summary=f"Engagement at Sunstone Border Pass during {weather}; supply reserves drained across both sides.",
        sim_time_min=sim_time_min,
    )
    sess.add(battle)
    sess.flush()
    return battle


def end_war_with_peace(sess: Session, war_id: str, sim_time_min: float, summary: str = "Negotiated peace restored trade and halted exhaustion.") -> WarRecordRow:
    war = sess.get(WarRecordRow, war_id)
    if not war:
        raise ValueError("War not found")
    war.status = "peace"
    war.ended_sim_time = sim_time_min
    dip = sess.query(DiplomacyRow).filter_by(timeline_id=war.timeline_id).first()
    if dip:
        dip.stance = "neutral"
        dip.trust = round(min(100.0, dip.trust + 10.0), 1)
        dip.last_event_summary = summary
    sess.add(MemorialRow(
        id=f"mem_{uuid.uuid4().hex[:8]}", timeline_id=war.timeline_id,
        title="Peace & Remembrance Marker", description=summary, location_id="town_square", created_sim_time=sim_time_min,
    ))
    for c in sess.query(CharacterRow).filter_by(timeline_id=war.timeline_id, is_alive=True).all():
        trigger_emotion(sess, timeline_id=war.timeline_id, character_id=c.id, emotion="hope", delta=18.0, cause="Peace agreement ended hostilities", sim_time_min=sim_time_min)
    sess.flush()
    return war


def heal_injuries(sess: Session, timeline_id: str, hours_elapsed: float) -> None:
    for inj in sess.query(CharacterInjuryRow).filter_by(timeline_id=timeline_id, healed=False).all():
        inj.recovery_remaining_hours = max(0.0, round(inj.recovery_remaining_hours - hours_elapsed, 1))
        if inj.recovery_remaining_hours <= 0:
            inj.healed = True
            cs = sess.get(CharacterCombatStatsRow, inj.character_id)
            if cs:
                cs.physical_condition = min(100.0, round(cs.physical_condition + 25.0, 1))
    sess.flush()
