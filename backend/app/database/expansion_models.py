"""Normalized SQLAlchemy ORM models for Project Echo Expansions (Features 26-45).

Zero modifications to existing 0001_initial tables — strictly additive and PostgreSQL-compatible.
"""
from __future__ import annotations

import time
from sqlalchemy import Boolean, Float, ForeignKey, Index, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


def _now() -> float:
    return time.time()


# ============================================================
# FEATURE 26 — PERCEPTION & BELIEF SYSTEM
# ============================================================

class PerceptionObservationRow(Base):
    __tablename__ = "perception_observations"
    __table_args__ = (Index("ix_obs_tl_char", "timeline_id", "observer_id"),)
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    observer_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), index=True)
    source_event_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    subject_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    location_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    mode: Mapped[str] = mapped_column(String(24), default="witnessed")  # witnessed|told|inferred|rumored
    source_character_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    raw_fact: Mapped[str] = mapped_column(Text, nullable=False)
    interpretation: Mapped[str] = mapped_column(Text, nullable=False)
    reliability: Mapped[float] = mapped_column(Float, default=0.9)
    misunderstood: Mapped[bool] = mapped_column(Boolean, default=False)
    sim_time_min: Mapped[float] = mapped_column(Float, default=0.0)


class CharacterBeliefRow(Base):
    __tablename__ = "character_beliefs"
    __table_args__ = (Index("ix_beliefs_tl_char", "timeline_id", "character_id"),)
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), index=True)
    topic_key: Mapped[str] = mapped_column(String(80), nullable=False)
    subject_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    statement: Mapped[str] = mapped_column(Text, nullable=False)
    epistemic_status: Mapped[str] = mapped_column(String(24), default="believed")  # witnessed|told|believed|suspected|uncertain|misunderstood
    confidence: Mapped[float] = mapped_column(Float, default=0.7)
    provenance_obs_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    contradicts_belief_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    revision_count: Mapped[int] = mapped_column(Integer, default=0)
    updated_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


# ============================================================
# FEATURE 27 — LONG-TERM PLANNING ENGINE
# ============================================================

class CharacterPlanRow(Base):
    __tablename__ = "character_plans"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), index=True)
    goal_type: Mapped[str] = mapped_column(String(40), default="establish_business")
    title: Mapped[str] = mapped_column(String(140), nullable=False)
    priority: Mapped[int] = mapped_column(Integer, default=6)
    status: Mapped[str] = mapped_column(String(24), default="active")  # active|paused|revised|completed|cancelled
    progress_pct: Mapped[float] = mapped_column(Float, default=0.0)
    reserved_resources_json: Mapped[dict] = mapped_column(JSON, default=dict)
    fallback_strategy: Mapped[str] = mapped_column(String(180), default="")
    revision_notes: Mapped[str] = mapped_column(Text, default="")
    created_sim_time: Mapped[float] = mapped_column(Float, default=0.0)
    updated_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class PlanStepRow(Base):
    __tablename__ = "plan_steps"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    plan_id: Mapped[str] = mapped_column(ForeignKey("character_plans.id", ondelete="CASCADE"), index=True)
    step_order: Mapped[int] = mapped_column(Integer, nullable=False)
    step_key: Mapped[str] = mapped_column(String(48), nullable=False)
    description: Mapped[str] = mapped_column(String(200), nullable=False)
    depends_on_key: Mapped[str | None] = mapped_column(String(48), nullable=True)
    required_resource: Mapped[str | None] = mapped_column(String(32), nullable=True)
    required_qty: Mapped[float] = mapped_column(Float, default=0.0)
    status: Mapped[str] = mapped_column(String(24), default="pending")  # pending|in_progress|completed|blocked|skipped
    completed_sim_time: Mapped[float | None] = mapped_column(Float, nullable=True)


# ============================================================
# FEATURE 28 — GOVERNANCE & LAWS
# ============================================================

class GovernanceProfileRow(Base):
    __tablename__ = "governance_profiles"
    civilization_id: Mapped[str] = mapped_column(ForeignKey("civilizations.id", ondelete="CASCADE"), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    system_type: Mapped[str] = mapped_column(String(32), default="council")  # council|stewardship|guild_assembly|oligarchy|elder_circle
    leader_character_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    council_members_json: Mapped[list] = mapped_column(JSON, default=list)
    public_approval: Mapped[float] = mapped_column(Float, default=68.0)
    stability: Mapped[float] = mapped_column(Float, default=74.0)
    updated_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class GovernanceProposalRow(Base):
    __tablename__ = "governance_proposals"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    civilization_id: Mapped[str] = mapped_column(ForeignKey("civilizations.id", ondelete="CASCADE"), index=True)
    proposer_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    proposal_type: Mapped[str] = mapped_column(String(32), default="law")  # law|tax|ration|leadership|treaty
    title: Mapped[str] = mapped_column(String(140), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    rule_effect_json: Mapped[dict] = mapped_column(JSON, default=dict)
    votes_for: Mapped[int] = mapped_column(Integer, default=0)
    votes_against: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(24), default="open")  # open|enacted|rejected
    created_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class LawRow(Base):
    __tablename__ = "laws"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    civilization_id: Mapped[str] = mapped_column(ForeignKey("civilizations.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(140), nullable=False)
    rule_key: Mapped[str] = mapped_column(String(48), default="ration_limit")
    description: Mapped[str] = mapped_column(Text, default="")
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    compliance_rate: Mapped[float] = mapped_column(Float, default=0.82)
    enacted_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class VoteRow(Base):
    __tablename__ = "votes"
    __table_args__ = (UniqueConstraint("proposal_id", "voter_id", name="uq_prop_voter"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    proposal_id: Mapped[str] = mapped_column(ForeignKey("governance_proposals.id", ondelete="CASCADE"), index=True)
    voter_id: Mapped[str] = mapped_column(String(64), nullable=False)
    choice: Mapped[str] = mapped_column(String(12), nullable=False)  # for|against|abstain
    rationale: Mapped[str] = mapped_column(String(180), default="")


# ============================================================
# FEATURE 29 & 40 — NEGOTIATIONS, AGREEMENTS & DIPLOMATIC TREATIES
# ============================================================

class AgreementRow(Base):
    __tablename__ = "agreements"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    agreement_type: Mapped[str] = mapped_column(String(32), default="trade")  # trade|partnership|mediation|alliance|peace|reparation
    party_a_type: Mapped[str] = mapped_column(String(20), default="character")
    party_a_id: Mapped[str] = mapped_column(String(64), nullable=False)
    party_b_type: Mapped[str] = mapped_column(String(20), default="character")
    party_b_id: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(140), nullable=False)
    terms_json: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[str] = mapped_column(String(24), default="proposed")  # proposed|active|fulfilled|broken|expired|rejected
    expires_sim_time: Mapped[float] = mapped_column(Float, default=999999.0)
    created_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class NegotiationRecordRow(Base):
    __tablename__ = "negotiation_records"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    agreement_id: Mapped[str | None] = mapped_column(ForeignKey("agreements.id", ondelete="SET NULL"), nullable=True)
    mediator_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    outcome: Mapped[str] = mapped_column(String(24), default="ongoing")  # agreed|stalled|collapsed|mediated
    sim_time_min: Mapped[float] = mapped_column(Float, default=0.0)


class DiplomaticTreatyRow(Base):
    __tablename__ = "diplomatic_treaties"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    civ_a_id: Mapped[str] = mapped_column(ForeignKey("civilizations.id", ondelete="CASCADE"))
    civ_b_id: Mapped[str] = mapped_column(ForeignKey("civilizations.id", ondelete="CASCADE"))
    treaty_type: Mapped[str] = mapped_column(String(32), default="trade_pact")  # trade_pact|alliance|sanctions|ceasefire|peace_treaty|reparations
    terms_json: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[str] = mapped_column(String(24), default="active")
    signed_sim_time: Mapped[float] = mapped_column(Float, default=0.0)
    expires_sim_time: Mapped[float | None] = mapped_column(Float, nullable=True)


# ============================================================
# FEATURE 30 — ECOLOGY & WILDLIFE
# ============================================================

class EcologyStateRow(Base):
    __tablename__ = "ecology_states"
    region_id: Mapped[str] = mapped_column(ForeignKey("world_regions.id", ondelete="CASCADE"), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    forest_cover_pct: Mapped[float] = mapped_column(Float, default=72.0)
    soil_fertility_pct: Mapped[float] = mapped_column(Float, default=80.0)
    plant_biomass: Mapped[float] = mapped_column(Float, default=75.0)
    water_quality_pct: Mapped[float] = mapped_column(Float, default=88.0)
    balance_index: Mapped[float] = mapped_column(Float, default=79.0)
    depletion_stress: Mapped[float] = mapped_column(Float, default=8.0)
    updated_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class WildlifePopulationRow(Base):
    __tablename__ = "wildlife_populations"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    region_id: Mapped[str] = mapped_column(ForeignKey("world_regions.id", ondelete="CASCADE"), index=True)
    species: Mapped[str] = mapped_column(String(48), nullable=False)
    role: Mapped[str] = mapped_column(String(24), default="herbivore")  # pollinator|herbivore|predator|fish
    population: Mapped[float] = mapped_column(Float, default=40.0)
    carrying_capacity: Mapped[float] = mapped_column(Float, default=100.0)
    habitat_health: Mapped[float] = mapped_column(Float, default=80.0)


# ============================================================
# FEATURE 31 — INFRASTRUCTURE & LOGISTICS
# ============================================================

class InfrastructureNodeRow(Base):
    __tablename__ = "infrastructure_nodes"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    node_type: Mapped[str] = mapped_column(String(32), default="road")  # road|warehouse|bridge|port|granary_depot
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    location_id: Mapped[str] = mapped_column(String(48), nullable=False)
    condition_pct: Mapped[float] = mapped_column(Float, default=88.0)
    capacity: Mapped[float] = mapped_column(Float, default=120.0)
    maintenance_cost: Mapped[float] = mapped_column(Float, default=2.0)
    status: Mapped[str] = mapped_column(String(24), default="operational")  # operational|degraded|failed


class SupplyRouteRow(Base):
    __tablename__ = "supply_routes"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    from_location: Mapped[str] = mapped_column(String(48), nullable=False)
    to_location: Mapped[str] = mapped_column(String(48), nullable=False)
    road_quality: Mapped[float] = mapped_column(Float, default=0.8)  # 0.1..1.0
    travel_cost: Mapped[float] = mapped_column(Float, default=1.0)
    bottleneck_score: Mapped[float] = mapped_column(Float, default=0.1)
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class LogisticsShipmentRow(Base):
    __tablename__ = "logistics_shipments"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    route_id: Mapped[str] = mapped_column(ForeignKey("supply_routes.id", ondelete="CASCADE"))
    resource_key: Mapped[str] = mapped_column(String(32), nullable=False)
    quantity: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="in_transit")  # in_transit|delivered|delayed|lost
    sim_time_min: Mapped[float] = mapped_column(Float, default=0.0)


# ============================================================
# FEATURE 32 — MIGRATION & POPULATION DYNAMICS
# ============================================================

class MigrationRecordRow(Base):
    __tablename__ = "migration_records"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    character_id: Mapped[str] = mapped_column(String(64), nullable=False)
    character_name: Mapped[str] = mapped_column(String(120), nullable=False)
    from_civ_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    to_civ_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    reason: Mapped[str] = mapped_column(String(200), nullable=False)
    motivation_type: Mapped[str] = mapped_column(String(32), default="opportunity")  # opportunity|scarcity|war|family|culture
    knowledge_transferred: Mapped[list] = mapped_column(JSON, default=list)
    integration_pct: Mapped[float] = mapped_column(Float, default=55.0)
    sim_time_min: Mapped[float] = mapped_column(Float, default=0.0)


# ============================================================
# FEATURE 33 — ECHO WORLD WORKSHOP
# ============================================================

class WorldTemplateRow(Base):
    __tablename__ = "world_templates"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    version: Mapped[str] = mapped_column(String(24), default="1.0.0")
    description: Mapped[str] = mapped_column(Text, default="")
    config_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    created_at: Mapped[float] = mapped_column(Float, default=_now)
    updated_at: Mapped[float] = mapped_column(Float, default=_now)


# ============================================================
# FEATURE 34 — DECISION OBSERVATORY
# ============================================================

class DecisionRecordRow(Base):
    __tablename__ = "decision_records"
    __table_args__ = (Index("ix_dec_tl_char", "timeline_id", "character_id"),)
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), index=True)
    sim_time_min: Mapped[float] = mapped_column(Float, default=0.0)
    character_state_json: Mapped[dict] = mapped_column(JSON, default=dict)
    observations_json: Mapped[list] = mapped_column(JSON, default=list)
    memories_json: Mapped[list] = mapped_column(JSON, default=list)
    active_goals_json: Mapped[list] = mapped_column(JSON, default=list)
    available_actions_json: Mapped[list] = mapped_column(JSON, default=list)
    selected_action: Mapped[str] = mapped_column(String(48), nullable=False)
    rationale_summary: Mapped[str] = mapped_column(String(240), default="")  # Concise summary ONLY (no hidden CoT)
    validation_passed: Mapped[bool] = mapped_column(Boolean, default=True)
    outcome_summary: Mapped[str] = mapped_column(String(200), default="")
    source_mode: Mapped[str] = mapped_column(String(24), default="deterministic")


# ============================================================
# FEATURE 35 — CIVILIZATION RESILIENCE & CRISES
# ============================================================

class CrisisRow(Base):
    __tablename__ = "crises"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    civilization_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    crisis_type: Mapped[str] = mapped_column(String(40), nullable=False)  # shortage|infra_failure|economic|ecological|population|supply_chain|war
    title: Mapped[str] = mapped_column(String(140), nullable=False)
    severity: Mapped[float] = mapped_column(Float, default=0.6)
    status: Mapped[str] = mapped_column(String(24), default="active")  # active|mitigating|resolved
    emergency_plan: Mapped[str] = mapped_column(Text, default="")
    started_sim_time: Mapped[float] = mapped_column(Float, default=0.0)
    resolved_sim_time: Mapped[float | None] = mapped_column(Float, nullable=True)


class ResilienceSnapshotRow(Base):
    __tablename__ = "resilience_snapshots"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    overall_score: Mapped[float] = mapped_column(Float, default=75.0)
    food_buffer_score: Mapped[float] = mapped_column(Float, default=75.0)
    infra_score: Mapped[float] = mapped_column(Float, default=80.0)
    social_cohesion_score: Mapped[float] = mapped_column(Float, default=70.0)
    ecology_score: Mapped[float] = mapped_column(Float, default=78.0)
    sim_time_min: Mapped[float] = mapped_column(Float, default=0.0)


# ============================================================
# FEATURE 36 — ADVANCED EMOTIONAL DEPTH (20 Emotions)
# ============================================================

class EmotionalTriggerRow(Base):
    __tablename__ = "emotional_triggers"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), index=True)
    emotion: Mapped[str] = mapped_column(String(32), nullable=False)
    delta: Mapped[float] = mapped_column(Float, nullable=False)
    cause: Mapped[str] = mapped_column(String(220), nullable=False)
    source_event_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    sim_time_min: Mapped[float] = mapped_column(Float, default=0.0)


class EmotionalHistoryRow(Base):
    __tablename__ = "emotional_history"
    __table_args__ = (Index("ix_emohist_char", "character_id", "sim_time_min"),)
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    # 20 distinct cause-driven emotions (0..100)
    anger: Mapped[float] = mapped_column(Float, default=6.0)
    fear: Mapped[float] = mapped_column(Float, default=8.0)
    happiness: Mapped[float] = mapped_column(Float, default=66.0)
    sadness: Mapped[float] = mapped_column(Float, default=10.0)
    jealousy: Mapped[float] = mapped_column(Float, default=5.0)
    pride: Mapped[float] = mapped_column(Float, default=38.0)
    shame: Mapped[float] = mapped_column(Float, default=4.0)
    guilt: Mapped[float] = mapped_column(Float, default=4.0)
    gratitude: Mapped[float] = mapped_column(Float, default=32.0)
    affection: Mapped[float] = mapped_column(Float, default=36.0)
    hatred: Mapped[float] = mapped_column(Float, default=2.0)
    loyalty: Mapped[float] = mapped_column(Float, default=58.0)
    resentment: Mapped[float] = mapped_column(Float, default=5.0)
    grief: Mapped[float] = mapped_column(Float, default=0.0)
    excitement: Mapped[float] = mapped_column(Float, default=34.0)
    hope: Mapped[float] = mapped_column(Float, default=64.0)
    despair: Mapped[float] = mapped_column(Float, default=4.0)
    suspicion: Mapped[float] = mapped_column(Float, default=10.0)
    courage: Mapped[float] = mapped_column(Float, default=56.0)
    frustration: Mapped[float] = mapped_column(Float, default=8.0)
    sim_time_min: Mapped[float] = mapped_column(Float, default=0.0)


# ============================================================
# FEATURE 37 — PHYSICAL CONFLICT, COMBAT & INJURIES
# ============================================================

class CharacterCombatStatsRow(Base):
    __tablename__ = "character_combat_stats"
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), primary_key=True)
    strength: Mapped[float] = mapped_column(Float, default=50.0)
    agility: Mapped[float] = mapped_column(Float, default=50.0)
    stamina: Mapped[float] = mapped_column(Float, default=60.0)
    combat_exp: Mapped[float] = mapped_column(Float, default=5.0)
    physical_condition: Mapped[float] = mapped_column(Float, default=100.0)
    confidence: Mapped[float] = mapped_column(Float, default=55.0)


class PersonalConflictRow(Base):
    __tablename__ = "personal_conflicts"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    initiator_id: Mapped[str] = mapped_column(String(64), nullable=False)
    target_id: Mapped[str] = mapped_column(String(64), nullable=False)
    cause: Mapped[str] = mapped_column(String(200), nullable=False)
    stage: Mapped[str] = mapped_column(String(32), default="disagreement")  # disagreement|verbal_argument|insults|intimidation|confrontation|combat|injury|surrender|resolved|hostile
    severity: Mapped[float] = mapped_column(Float, default=0.35)
    outcome: Mapped[str] = mapped_column(String(32), default="active")
    started_sim_time: Mapped[float] = mapped_column(Float, default=0.0)
    updated_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class CombatEncounterRow(Base):
    __tablename__ = "combat_encounters"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    conflict_id: Mapped[str | None] = mapped_column(ForeignKey("personal_conflicts.id", ondelete="SET NULL"), nullable=True)
    fighter_a_id: Mapped[str] = mapped_column(String(64), nullable=False)
    fighter_b_id: Mapped[str] = mapped_column(String(64), nullable=False)
    winner_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    resolution: Mapped[str] = mapped_column(String(32), default="surrender")  # surrender|intervention|walked_away|injury
    summary: Mapped[str] = mapped_column(Text, default="")
    sim_time_min: Mapped[float] = mapped_column(Float, default=0.0)


class CharacterInjuryRow(Base):
    __tablename__ = "character_injuries"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), index=True)
    injury_type: Mapped[str] = mapped_column(String(48), default="bruised_shoulder")
    severity: Mapped[float] = mapped_column(Float, default=0.3)
    recovery_remaining_hours: Mapped[float] = mapped_column(Float, default=48.0)
    cause: Mapped[str] = mapped_column(String(180), default="")
    healed: Mapped[bool] = mapped_column(Boolean, default=False)
    sim_time_min: Mapped[float] = mapped_column(Float, default=0.0)


# ============================================================
# FEATURE 38 — FACTIONS & POWER STRUGGLES
# ============================================================

class FactionRow(Base):
    __tablename__ = "factions"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    civilization_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    ideology: Mapped[str] = mapped_column(String(64), default="stewardship")
    leader_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    influence: Mapped[float] = mapped_column(Float, default=50.0)
    grievance: Mapped[str] = mapped_column(String(200), default="")
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class FactionMemberRow(Base):
    __tablename__ = "faction_members"
    __table_args__ = (UniqueConstraint("faction_id", "character_id", name="uq_fac_member"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    faction_id: Mapped[str] = mapped_column(ForeignKey("factions.id", ondelete="CASCADE"), index=True)
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), index=True)
    role: Mapped[str] = mapped_column(String(24), default="member")  # leader|officer|member
    loyalty: Mapped[float] = mapped_column(Float, default=65.0)


class FactionRelationshipRow(Base):
    __tablename__ = "faction_relationships"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    faction_a_id: Mapped[str] = mapped_column(ForeignKey("factions.id", ondelete="CASCADE"))
    faction_b_id: Mapped[str] = mapped_column(ForeignKey("factions.id", ondelete="CASCADE"))
    stance: Mapped[str] = mapped_column(String(24), default="rival")  # allied|neutral|rival|hostile
    tension: Mapped[float] = mapped_column(Float, default=40.0)


# ============================================================
# FEATURE 39 — AUTONOMOUS WARFARE & MILITARY
# ============================================================

class MilitaryOrganizationRow(Base):
    __tablename__ = "military_organizations"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    civilization_id: Mapped[str] = mapped_column(ForeignKey("civilizations.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    commander_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    readiness: Mapped[float] = mapped_column(Float, default=60.0)
    morale: Mapped[float] = mapped_column(Float, default=72.0)
    supply_level: Mapped[float] = mapped_column(Float, default=75.0)


class MilitaryUnitRow(Base):
    __tablename__ = "military_units"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    org_id: Mapped[str] = mapped_column(ForeignKey("military_organizations.id", ondelete="CASCADE"), index=True)
    unit_role: Mapped[str] = mapped_column(String(32), default="militia")  # militia|scout|warden|engineer
    strength: Mapped[float] = mapped_column(Float, default=50.0)
    headcount: Mapped[int] = mapped_column(Integer, default=12)
    morale: Mapped[float] = mapped_column(Float, default=72.0)


class WarRecordRow(Base):
    __tablename__ = "war_records"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    aggressor_civ_id: Mapped[str] = mapped_column(ForeignKey("civilizations.id", ondelete="CASCADE"))
    defender_civ_id: Mapped[str] = mapped_column(ForeignKey("civilizations.id", ondelete="CASCADE"))
    cause: Mapped[str] = mapped_column(String(220), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="active")  # active|ceasefire|peace|ended
    aggressor_exhaustion: Mapped[float] = mapped_column(Float, default=0.0)
    defender_exhaustion: Mapped[float] = mapped_column(Float, default=0.0)
    winner_civ_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    started_sim_time: Mapped[float] = mapped_column(Float, default=0.0)
    ended_sim_time: Mapped[float | None] = mapped_column(Float, nullable=True)


class MilitaryCampaignRow(Base):
    __tablename__ = "military_campaigns"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    war_id: Mapped[str] = mapped_column(ForeignKey("war_records.id", ondelete="CASCADE"), index=True)
    civ_id: Mapped[str] = mapped_column(String(64), nullable=False)
    objective: Mapped[str] = mapped_column(String(160), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="active")


class BattleRecordRow(Base):
    __tablename__ = "battle_records"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    war_id: Mapped[str] = mapped_column(ForeignKey("war_records.id", ondelete="CASCADE"), index=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    region_name: Mapped[str] = mapped_column(String(120), default="Border Pass")
    terrain: Mapped[str] = mapped_column(String(32), default="hills")
    weather: Mapped[str] = mapped_column(String(24), default="clear")
    victor_civ_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    summary: Mapped[str] = mapped_column(Text, default="")
    supply_impact: Mapped[float] = mapped_column(Float, default=10.0)
    sim_time_min: Mapped[float] = mapped_column(Float, default=0.0)


class MemorialRow(Base):
    __tablename__ = "memorials"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(140), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    location_id: Mapped[str] = mapped_column(String(48), default="town_square")
    created_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


# ============================================================
# FEATURES 42, 43, 44 — CRIME, JUSTICE, REPUTATION & RECONCILIATION
# ============================================================

class CrimeRecordRow(Base):
    __tablename__ = "crime_records"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    offense_type: Mapped[str] = mapped_column(String(32), nullable=False)  # theft|fraud|property_dispute|deception|trespassing|sabotage|corruption|breach
    actual_perpetrator_id: Mapped[str | None] = mapped_column(String(64), nullable=True)  # Hidden from characters!
    victim_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    evidence_json: Mapped[list] = mapped_column(JSON, default=list)
    reported: Mapped[bool] = mapped_column(Boolean, default=True)
    sim_time_min: Mapped[float] = mapped_column(Float, default=0.0)


class InvestigationRow(Base):
    __tablename__ = "investigations"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    crime_id: Mapped[str] = mapped_column(ForeignKey("crime_records.id", ondelete="CASCADE"), index=True)
    investigator_id: Mapped[str] = mapped_column(String(64), nullable=False)
    suspects_json: Mapped[list] = mapped_column(JSON, default=list)
    evidence_found_json: Mapped[list] = mapped_column(JSON, default=list)
    confidence: Mapped[float] = mapped_column(Float, default=0.4)
    status: Mapped[str] = mapped_column(String(24), default="open")  # open|closed|inconclusive


class JusticeCaseRow(Base):
    __tablename__ = "justice_cases"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    crime_id: Mapped[str] = mapped_column(ForeignKey("crime_records.id", ondelete="CASCADE"))
    accused_id: Mapped[str] = mapped_column(String(64), nullable=False)
    verdict: Mapped[str] = mapped_column(String(24), default="pending")  # pending|guilty|acquitted|settled
    penalty: Mapped[str] = mapped_column(String(160), default="")
    decided_sim_time: Mapped[float | None] = mapped_column(Float, nullable=True)


class ReputationRecordRow(Base):
    __tablename__ = "reputation_records"
    __table_args__ = (UniqueConstraint("timeline_id", "subject_id", "community_id", name="uq_rep_comm"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    subject_id: Mapped[str] = mapped_column(String(64), nullable=False)
    community_id: Mapped[str] = mapped_column(String(64), nullable=False)
    trustworthiness: Mapped[float] = mapped_column(Float, default=65.0)
    popularity: Mapped[float] = mapped_column(Float, default=60.0)
    leadership_rep: Mapped[float] = mapped_column(Float, default=50.0)
    social_influence: Mapped[float] = mapped_column(Float, default=45.0)
    reliability: Mapped[float] = mapped_column(Float, default=65.0)
    controversies_json: Mapped[list] = mapped_column(JSON, default=list)


class ReconciliationEventRow(Base):
    __tablename__ = "reconciliation_events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    actor_id: Mapped[str] = mapped_column(String(64), nullable=False)
    target_id: Mapped[str] = mapped_column(String(64), nullable=False)
    action_kind: Mapped[str] = mapped_column(String(32), nullable=False)  # grudge|apology|forgiveness|rejection|revenge|rebuild_trust
    summary: Mapped[str] = mapped_column(Text, default="")
    outcome: Mapped[str] = mapped_column(String(24), default="recorded")
    sim_time_min: Mapped[float] = mapped_column(Float, default=0.0)


# ============================================================
# FEATURE 45 — DYNAMIC STORY DIRECTOR
# ============================================================

class StoryDirectorEventRow(Base):
    __tablename__ = "story_director_events"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    trigger_pattern: Mapped[str] = mapped_column(String(48), nullable=False)
    title: Mapped[str] = mapped_column(String(140), nullable=False)
    rationale: Mapped[str] = mapped_column(Text, default="")
    proposed_action_json: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[str] = mapped_column(String(24), default="suggested")  # suggested|accepted|rejected|expired
    created_sim_time: Mapped[float] = mapped_column(Float, default=0.0)
