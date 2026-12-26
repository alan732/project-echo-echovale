"""Normalized SQLAlchemy ORM schema covering all Project Echo v1.0 tables (55+ tables)."""
from __future__ import annotations

import time
from sqlalchemy import (
    Boolean,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


def _now() -> float:
    return time.time()


# ============================================================
# CORE WORLD & TIMELINE TABLES
# ============================================================

class WorldRow(Base):
    __tablename__ = "worlds"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    seed: Mapped[int] = mapped_column(Integer, default=42)
    active_timeline_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    created_at: Mapped[float] = mapped_column(Float, default=_now)
    updated_at: Mapped[float] = mapped_column(Float, default=_now)


class TimelineRow(Base):
    __tablename__ = "timelines"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    world_id: Mapped[str] = mapped_column(ForeignKey("worlds.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    parent_timeline_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    fork_event_seq: Mapped[int | None] = mapped_column(Integer, nullable=True)
    starting_snapshot_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="running")  # running | paused | archived
    speed: Mapped[int] = mapped_column(Integer, default=1)
    sim_tick: Mapped[int] = mapped_column(Integer, default=0)
    sim_time_min: Mapped[float] = mapped_column(Float, default=480.0)  # Day 1 08:00
    next_event_seq: Mapped[int] = mapped_column(Integer, default=1)
    season: Mapped[str] = mapped_column(String(24), default="spring")
    weather: Mapped[str] = mapped_column(String(24), default="golden")
    temperature_c: Mapped[float] = mapped_column(Float, default=18.0)
    wind_kph: Mapped[float] = mapped_column(Float, default=8.0)
    rng_seed: Mapped[int] = mapped_column(Integer, default=42)
    rng_state_b64: Mapped[str | None] = mapped_column(Text, nullable=True)
    state_hash: Mapped[str] = mapped_column(String(64), default="")
    ai_profile_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[float] = mapped_column(Float, default=_now)


class WorldSnapshotRow(Base):
    __tablename__ = "world_snapshots"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    world_id: Mapped[str] = mapped_column(ForeignKey("worlds.id", ondelete="CASCADE"), index=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    label: Mapped[str] = mapped_column(String(120), default="Checkpoint")
    sim_tick: Mapped[int] = mapped_column(Integer, nullable=False)
    sim_time_min: Mapped[float] = mapped_column(Float, nullable=False)
    event_seq: Mapped[int] = mapped_column(Integer, default=0)
    state_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    payload_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    created_at: Mapped[float] = mapped_column(Float, default=_now)


class WorldEventRow(Base):
    """Append-only event log powering history, replay, causality & comparisons."""
    __tablename__ = "world_events"
    __table_args__ = (
        Index("ix_world_events_tl_seq", "timeline_id", "seq"),
        Index("ix_world_events_tl_type", "timeline_id", "event_type"),
    )
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    world_id: Mapped[str] = mapped_column(ForeignKey("worlds.id", ondelete="CASCADE"), index=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    seq: Mapped[int] = mapped_column(Integer, nullable=False)
    sim_tick: Mapped[int] = mapped_column(Integer, nullable=False)
    sim_time_min: Mapped[float] = mapped_column(Float, nullable=False)
    day: Mapped[int] = mapped_column(Integer, default=1)
    event_type: Mapped[str] = mapped_column(String(48), nullable=False)
    category: Mapped[str] = mapped_column(String(32), default="system")
    title: Mapped[str] = mapped_column(String(140), nullable=False)
    details: Mapped[str] = mapped_column(Text, default="")
    source_entity_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    location_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    civilization_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    participants_json: Mapped[list] = mapped_column(JSON, default=list)
    causation_event_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    source_mode: Mapped[str] = mapped_column(String(24), default="deterministic")  # deterministic|ai|fallback|observer|system
    importance: Mapped[int] = mapped_column(Integer, default=5)
    payload_json: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[float] = mapped_column(Float, default=_now)


class WorldRuleRow(Base):
    __tablename__ = "world_rules"
    __table_args__ = (UniqueConstraint("timeline_id", "rule_key", name="uq_timeline_rule"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    rule_key: Mapped[str] = mapped_column(String(64), nullable=False)
    value_json: Mapped[dict] = mapped_column(JSON, default=dict)
    description: Mapped[str] = mapped_column(Text, default="")


class WorldRegionRow(Base):
    __tablename__ = "world_regions"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    region_key: Mapped[str] = mapped_column(String(48), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    biome: Mapped[str] = mapped_column(String(32), default="meadow")
    climate: Mapped[str] = mapped_column(String(32), default="temperate")
    center_x: Mapped[float] = mapped_column(Float, default=0.0)
    center_z: Mapped[float] = mapped_column(Float, default=0.0)
    radius: Mapped[float] = mapped_column(Float, default=24.0)
    natural_resources_json: Mapped[dict] = mapped_column(JSON, default=dict)
    explored: Mapped[bool] = mapped_column(Boolean, default=True)
    discovered_by_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    discovered_sim_time: Mapped[float] = mapped_column(Float, default=0.0)
    settlement_score: Mapped[float] = mapped_column(Float, default=0.6)


class LocationRow(Base):
    __tablename__ = "locations"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    region_id: Mapped[str | None] = mapped_column(ForeignKey("world_regions.id", ondelete="SET NULL"), nullable=True)
    loc_key: Mapped[str] = mapped_column(String(48), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(String(32), default="plaza")
    description: Mapped[str] = mapped_column(Text, default="")
    x: Mapped[float] = mapped_column(Float, default=0.0)
    y: Mapped[float] = mapped_column(Float, default=0.0)
    z: Mapped[float] = mapped_column(Float, default=0.0)
    indoor: Mapped[bool] = mapped_column(Boolean, default=False)
    shelter_quality: Mapped[float] = mapped_column(Float, default=0.5)
    stand_spots_json: Mapped[list] = mapped_column(JSON, default=list)


# ============================================================
# CHARACTER TABLES
# ============================================================

class CharacterRow(Base):
    __tablename__ = "characters"
    __table_args__ = (Index("ix_characters_tl_alive", "timeline_id", "is_alive"),)
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    char_key: Mapped[str] = mapped_column(String(48), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    profession: Mapped[str] = mapped_column(String(48), nullable=False)
    bio: Mapped[str] = mapped_column(Text, default="")
    civilization_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    home_location: Mapped[str] = mapped_column(String(48), default="residential")
    work_location: Mapped[str] = mapped_column(String(48), default="town_square")
    current_location: Mapped[str] = mapped_column(String(48), default="town_square")
    pos_x: Mapped[float] = mapped_column(Float, default=0.0)
    pos_y: Mapped[float] = mapped_column(Float, default=0.0)
    pos_z: Mapped[float] = mapped_column(Float, default=0.0)
    facing_angle: Mapped[float] = mapped_column(Float, default=0.0)
    is_moving: Mapped[bool] = mapped_column(Boolean, default=False)
    path_json: Mapped[list] = mapped_column(JSON, default=list)
    current_activity: Mapped[str] = mapped_column(String(32), default="reflect")
    activity_label: Mapped[str] = mapped_column(String(120), default="Observing the morning")
    activity_target_char: Mapped[str | None] = mapped_column(String(64), nullable=True)
    activity_target_loc: Mapped[str | None] = mapped_column(String(48), nullable=True)
    action_remaining_min: Mapped[float] = mapped_column(Float, default=12.0)
    speech_bubble: Mapped[str | None] = mapped_column(String(180), nullable=True)
    speech_expires_sim_min: Mapped[float] = mapped_column(Float, default=0.0)
    intent_summary: Mapped[str] = mapped_column(String(200), default="")
    last_decision_source: Mapped[str] = mapped_column(String(24), default="deterministic")
    last_ai_real_ts: Mapped[float] = mapped_column(Float, default=0.0)
    last_ai_sim_min: Mapped[float] = mapped_column(Float, default=-999.0)
    age_days: Mapped[float] = mapped_column(Float, default=8030.0)  # ~22 years in sim days
    life_stage: Mapped[str] = mapped_column(String(24), default="adult")  # child|youth|adult|elder|departed
    is_alive: Mapped[bool] = mapped_column(Boolean, default=True)
    departed_sim_time: Mapped[float | None] = mapped_column(Float, nullable=True)
    currency: Mapped[float] = mapped_column(Float, default=20.0)
    appearance_json: Mapped[dict] = mapped_column(JSON, default=dict)
    personal_values_json: Mapped[list] = mapped_column(JSON, default=list)
    motivations_json: Mapped[list] = mapped_column(JSON, default=list)
    expectations_json: Mapped[dict] = mapped_column(JSON, default=dict)
    family_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class CharacterTraitRow(Base):
    __tablename__ = "character_traits"
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), primary_key=True)
    curiosity: Mapped[float] = mapped_column(Float, default=0.5)
    sociability: Mapped[float] = mapped_column(Float, default=0.5)
    empathy: Mapped[float] = mapped_column(Float, default=0.5)
    conscientiousness: Mapped[float] = mapped_column(Float, default=0.5)
    independence: Mapped[float] = mapped_column(Float, default=0.5)
    risk_tolerance: Mapped[float] = mapped_column(Float, default=0.5)
    honesty: Mapped[float] = mapped_column(Float, default=0.6)
    ambition: Mapped[float] = mapped_column(Float, default=0.5)


class CharacterNeedRow(Base):
    __tablename__ = "character_needs"
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), primary_key=True)
    hunger: Mapped[float] = mapped_column(Float, default=20.0)   # 0 full, 100 hungry
    energy: Mapped[float] = mapped_column(Float, default=85.0)   # 0 exhausted, 100 rested
    social: Mapped[float] = mapped_column(Float, default=65.0)   # 0 lonely, 100 connected
    shelter: Mapped[float] = mapped_column(Float, default=90.0)  # 0 exposed, 100 sheltered
    purpose: Mapped[float] = mapped_column(Float, default=72.0)


class CharacterEmotionRow(Base):
    """Feature 01: Inner World & Emotional States."""
    __tablename__ = "character_emotions"
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), primary_key=True)
    happiness: Mapped[float] = mapped_column(Float, default=65.0)
    sadness: Mapped[float] = mapped_column(Float, default=12.0)
    frustration: Mapped[float] = mapped_column(Float, default=10.0)
    fear: Mapped[float] = mapped_column(Float, default=8.0)
    excitement: Mapped[float] = mapped_column(Float, default=35.0)
    curiosity_state: Mapped[float] = mapped_column(Float, default=55.0)
    belonging: Mapped[float] = mapped_column(Float, default=62.0)
    achievement: Mapped[float] = mapped_column(Float, default=45.0)
    security: Mapped[float] = mapped_column(Float, default=72.0)
    autonomy: Mapped[float] = mapped_column(Float, default=68.0)
    dominant_mood: Mapped[str] = mapped_column(String(24), default="content")


class CharacterGoalRow(Base):
    __tablename__ = "character_goals"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), index=True)
    horizon: Mapped[str] = mapped_column(String(16), default="short")  # short | long
    description: Mapped[str] = mapped_column(String(220), nullable=False)
    progress: Mapped[float] = mapped_column(Float, default=0.0)
    priority: Mapped[int] = mapped_column(Integer, default=5)
    status: Mapped[str] = mapped_column(String(20), default="active")  # active | completed | abandoned
    created_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class CharacterMemoryRow(Base):
    """Feature 03: Structured Memory Evolution & Fading."""
    __tablename__ = "character_memories"
    __table_args__ = (
        Index("ix_memories_char_time", "character_id", "created_sim_time"),
        Index("ix_memories_tl_strength", "timeline_id", "memory_strength"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), index=True)
    source_event_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    event_type: Mapped[str] = mapped_column(String(40), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    participants_json: Mapped[list] = mapped_column(JSON, default=list)
    related_character_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    related_location_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    importance: Mapped[int] = mapped_column(Integer, default=5)
    emotional_significance: Mapped[float] = mapped_column(Float, default=0.0)  # -1..1
    confidence: Mapped[float] = mapped_column(Float, default=0.9)             # 0..1
    memory_strength: Mapped[float] = mapped_column(Float, default=1.0)        # 0..1 decays & reinforces
    recall_count: Mapped[int] = mapped_column(Integer, default=0)
    created_sim_time: Mapped[float] = mapped_column(Float, default=0.0)
    last_recall_sim_time: Mapped[float] = mapped_column(Float, default=0.0)
    resolved: Mapped[bool] = mapped_column(Boolean, default=False)


class MemorySummaryRow(Base):
    __tablename__ = "memory_summaries"
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), primary_key=True)
    summary_text: Mapped[str] = mapped_column(Text, default="")
    key_promises_json: Mapped[list] = mapped_column(JSON, default=list)
    updated_sim_time: Mapped[float] = mapped_column(Float, default=0.0)
    memory_count_at_update: Mapped[int] = mapped_column(Integer, default=0)


class CharacterSecretRow(Base):
    """Feature 04: Secrets & Hidden Motivations with controlled visibility."""
    __tablename__ = "character_secrets"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    owner_character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), index=True)
    category: Mapped[str] = mapped_column(String(32), default="ambition")  # ambition|plan|disagreement|discovery|business|promise
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    sensitivity: Mapped[int] = mapped_column(Integer, default=7)
    known_by_json: Mapped[list] = mapped_column(JSON, default=list)  # explicit list of character_ids who know
    disclosed: Mapped[bool] = mapped_column(Boolean, default=False)
    created_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class CharacterRelationshipRow(Base):
    """Feature 05: Directional friendships & rivalries."""
    __tablename__ = "character_relationships"
    __table_args__ = (UniqueConstraint("timeline_id", "from_character_id", "to_character_id", name="uq_rel_dir"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    from_character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), index=True)
    to_character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), index=True)
    trust: Mapped[float] = mapped_column(Float, default=50.0)
    affinity: Mapped[float] = mapped_column(Float, default=50.0)
    familiarity: Mapped[float] = mapped_column(Float, default=35.0)
    respect: Mapped[float] = mapped_column(Float, default=50.0)
    suspicion: Mapped[float] = mapped_column(Float, default=10.0)
    gratitude: Mapped[float] = mapped_column(Float, default=15.0)
    label: Mapped[str] = mapped_column(String(24), default="acquaintance")  # friend|ally|rival|acquaintance|close_friend
    shared_experiences_count: Mapped[int] = mapped_column(Integer, default=0)
    recent_experiences_json: Mapped[list] = mapped_column(JSON, default=list)
    last_interaction_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class SkillDefinitionRow(Base):
    __tablename__ = "skill_definitions"
    key: Mapped[str] = mapped_column(String(40), primary_key=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    category: Mapped[str] = mapped_column(String(32), default="craft")
    description: Mapped[str] = mapped_column(Text, default="")


class ProfessionRow(Base):
    __tablename__ = "professions"
    key: Mapped[str] = mapped_column(String(40), primary_key=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    primary_skill_key: Mapped[str] = mapped_column(String(40), default="crafting")
    work_location: Mapped[str] = mapped_column(String(48), default="town_square")
    description: Mapped[str] = mapped_column(Text, default="")


class CharacterSkillRow(Base):
    """Feature 09: Skills & experience progression."""
    __tablename__ = "character_skills"
    __table_args__ = (UniqueConstraint("character_id", "skill_key", name="uq_char_skill"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), index=True)
    skill_key: Mapped[str] = mapped_column(String(40), nullable=False)
    level: Mapped[int] = mapped_column(Integer, default=1)
    xp: Mapped[float] = mapped_column(Float, default=0.0)
    mentor_id: Mapped[str | None] = mapped_column(String(64), nullable=True)


class CharacterLifeEventRow(Base):
    __tablename__ = "character_life_events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), index=True)
    sim_time_min: Mapped[float] = mapped_column(Float, nullable=False)
    event_type: Mapped[str] = mapped_column(String(40), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)


# ============================================================
# SOCIAL, RUMORS, LANGUAGE & CULTURE TABLES
# ============================================================

class ConversationRow(Base):
    __tablename__ = "conversations"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    location_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    participants_json: Mapped[list] = mapped_column(JSON, default=list)
    topic: Mapped[str] = mapped_column(String(160), default="")
    tone: Mapped[str] = mapped_column(String(24), default="warm")
    started_sim_time: Mapped[float] = mapped_column(Float, default=0.0)
    is_observer_chat: Mapped[bool] = mapped_column(Boolean, default=False)
    source_mode: Mapped[str] = mapped_column(String(24), default="deterministic")


class ConversationMessageRow(Base):
    __tablename__ = "conversation_messages"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id", ondelete="CASCADE"), index=True)
    speaker_id: Mapped[str] = mapped_column(String(64), nullable=False)  # character_id or "observer"
    speaker_name: Mapped[str] = mapped_column(String(80), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    tone: Mapped[str] = mapped_column(String(24), default="neutral")
    sim_time_min: Mapped[float] = mapped_column(Float, default=0.0)


class RumorRow(Base):
    """Feature 02: Rumor & Gossip Network."""
    __tablename__ = "rumors"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    origin_character_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    subject_character_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    original_claim: Mapped[str] = mapped_column(Text, nullable=False)
    truth_value: Mapped[float] = mapped_column(Float, default=0.7)  # 0 false..1 true
    topic: Mapped[str] = mapped_column(String(64), default="village")
    spread_count: Mapped[int] = mapped_column(Integer, default=0)
    created_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class RumorVersionRow(Base):
    __tablename__ = "rumor_versions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rumor_id: Mapped[str] = mapped_column(ForeignKey("rumors.id", ondelete="CASCADE"), index=True)
    version_num: Mapped[int] = mapped_column(Integer, default=1)
    claim_text: Mapped[str] = mapped_column(Text, nullable=False)
    distortion_level: Mapped[float] = mapped_column(Float, default=0.0)
    created_by_id: Mapped[str | None] = mapped_column(String(64), nullable=True)


class RumorTransmissionRow(Base):
    __tablename__ = "rumor_transmissions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rumor_id: Mapped[str] = mapped_column(ForeignKey("rumors.id", ondelete="CASCADE"), index=True)
    version_id: Mapped[int | None] = mapped_column(ForeignKey("rumor_versions.id", ondelete="SET NULL"), nullable=True)
    from_character_id: Mapped[str] = mapped_column(String(64), nullable=False)
    to_character_id: Mapped[str] = mapped_column(String(64), nullable=False)
    accepted: Mapped[bool] = mapped_column(Boolean, default=True)
    withheld: Mapped[bool] = mapped_column(Boolean, default=False)
    source_trust: Mapped[float] = mapped_column(Float, default=0.5)
    sim_time_min: Mapped[float] = mapped_column(Float, default=0.0)


class CharacterKnowledgeRow(Base):
    __tablename__ = "character_knowledge"
    __table_args__ = (UniqueConstraint("character_id", "knowledge_key", name="uq_char_knowledge"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), index=True)
    knowledge_key: Mapped[str] = mapped_column(String(64), nullable=False)
    category: Mapped[str] = mapped_column(String(32), default="discovery")
    confidence: Mapped[float] = mapped_column(Float, default=0.8)
    learned_from_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    learned_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class LanguageTermRow(Base):
    """Feature 18: Emergent shared vocabulary."""
    __tablename__ = "language_terms"
    __table_args__ = (UniqueConstraint("timeline_id", "term", name="uq_tl_term"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    term: Mapped[str] = mapped_column(String(64), nullable=False)
    meaning: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(32), default="expression")  # object|location|nickname|greeting|expression|profession|cultural
    origin_character_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    adoption_count: Mapped[int] = mapped_column(Integer, default=1)
    created_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class LanguageUsageRow(Base):
    __tablename__ = "language_usage"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    term_id: Mapped[int] = mapped_column(ForeignKey("language_terms.id", ondelete="CASCADE"), index=True)
    character_id: Mapped[str] = mapped_column(String(64), nullable=False)
    used_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class TraditionRow(Base):
    """Feature 10: Culture & traditions."""
    __tablename__ = "traditions"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    civilization_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(String(32), default="festival")  # festival|greeting|story|custom
    description: Mapped[str] = mapped_column(Text, default="")
    origin_summary: Mapped[str] = mapped_column(Text, default="")
    adoption_rate: Mapped[float] = mapped_column(Float, default=0.5)
    times_observed: Mapped[int] = mapped_column(Integer, default=1)
    created_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


# ============================================================
# ECONOMY, OWNERSHIP, BUSINESSES & CONSTRUCTION
# ============================================================

class ResourceTypeRow(Base):
    __tablename__ = "resource_types"
    key: Mapped[str] = mapped_column(String(32), primary_key=True)
    label: Mapped[str] = mapped_column(String(64), nullable=False)
    unit: Mapped[str] = mapped_column(String(24), default="units")
    base_price: Mapped[float] = mapped_column(Float, default=5.0)
    category: Mapped[str] = mapped_column(String(24), default="essential")


class InventoryRow(Base):
    __tablename__ = "inventories"
    __table_args__ = (UniqueConstraint("timeline_id", "owner_type", "owner_id", "resource_key", name="uq_inv_item"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    owner_type: Mapped[str] = mapped_column(String(24), nullable=False)  # world|civilization|business|character
    owner_id: Mapped[str] = mapped_column(String(64), nullable=False)
    resource_key: Mapped[str] = mapped_column(String(32), nullable=False)
    quantity: Mapped[float] = mapped_column(Float, default=0.0)
    max_capacity: Mapped[float] = mapped_column(Float, default=500.0)
    market_price: Mapped[float] = mapped_column(Float, default=5.0)


class TradeTransactionRow(Base):
    __tablename__ = "trade_transactions"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    buyer_type: Mapped[str] = mapped_column(String(24), nullable=False)
    buyer_id: Mapped[str] = mapped_column(String(64), nullable=False)
    seller_type: Mapped[str] = mapped_column(String(24), nullable=False)
    seller_id: Mapped[str] = mapped_column(String(64), nullable=False)
    resource_key: Mapped[str] = mapped_column(String(32), nullable=False)
    quantity: Mapped[float] = mapped_column(Float, nullable=False)
    unit_price: Mapped[float] = mapped_column(Float, nullable=False)
    total_currency: Mapped[float] = mapped_column(Float, nullable=False)
    reason: Mapped[str] = mapped_column(String(160), default="")
    sim_time_min: Mapped[float] = mapped_column(Float, default=0.0)


class BusinessRow(Base):
    __tablename__ = "businesses"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    business_type: Mapped[str] = mapped_column(String(32), nullable=False)
    owner_character_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    location_id: Mapped[str] = mapped_column(String(48), nullable=False)
    treasury: Mapped[float] = mapped_column(Float, default=40.0)
    total_income: Mapped[float] = mapped_column(Float, default=0.0)
    total_expenses: Mapped[float] = mapped_column(Float, default=0.0)
    produces_resource: Mapped[str] = mapped_column(String(32), default="food")
    employees_json: Mapped[list] = mapped_column(JSON, default=list)
    suppliers_json: Mapped[list] = mapped_column(JSON, default=list)
    created_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class PropertyRow(Base):
    __tablename__ = "properties"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    property_type: Mapped[str] = mapped_column(String(32), nullable=False)  # home|shop|workshop|farmland|warehouse|commercial
    location_id: Mapped[str] = mapped_column(String(48), nullable=False)
    estimated_value: Mapped[float] = mapped_column(Float, default=80.0)


class PropertyOwnershipRow(Base):
    __tablename__ = "property_ownership"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    property_id: Mapped[str] = mapped_column(ForeignKey("properties.id", ondelete="CASCADE"), index=True)
    owner_character_id: Mapped[str] = mapped_column(String(64), nullable=False)
    share_pct: Mapped[float] = mapped_column(Float, default=100.0)
    acquired_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class ConstructionProjectRow(Base):
    """Feature 08: 9-stage autonomous construction lifecycle."""
    __tablename__ = "construction_projects"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    building_type: Mapped[str] = mapped_column(String(40), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    location_id: Mapped[str] = mapped_column(String(48), nullable=False)
    proposer_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    stage: Mapped[str] = mapped_column(String(32), default="proposed")  # proposed|validated|allocated|building|completed|cancelled
    reason: Mapped[str] = mapped_column(Text, default="")
    progress_pct: Mapped[float] = mapped_column(Float, default=0.0)
    assigned_workers_json: Mapped[list] = mapped_column(JSON, default=list)
    pos_x: Mapped[float] = mapped_column(Float, default=0.0)
    pos_z: Mapped[float] = mapped_column(Float, default=0.0)
    started_sim_time: Mapped[float] = mapped_column(Float, default=0.0)
    completed_sim_time: Mapped[float | None] = mapped_column(Float, nullable=True)


class ConstructionMaterialRow(Base):
    __tablename__ = "construction_materials"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("construction_projects.id", ondelete="CASCADE"), index=True)
    resource_key: Mapped[str] = mapped_column(String(32), nullable=False)
    required_qty: Mapped[float] = mapped_column(Float, nullable=False)
    allocated_qty: Mapped[float] = mapped_column(Float, default=0.0)


class BuildingRow(Base):
    __tablename__ = "buildings"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    project_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    building_type: Mapped[str] = mapped_column(String(40), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    location_id: Mapped[str] = mapped_column(String(48), nullable=False)
    owner_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    pos_x: Mapped[float] = mapped_column(Float, default=0.0)
    pos_z: Mapped[float] = mapped_column(Float, default=0.0)
    built_sim_time: Mapped[float] = mapped_column(Float, default=0.0)
    historical_note: Mapped[str] = mapped_column(Text, default="")


# ============================================================
# CIVILIZATIONS, ENVIRONMENT, DISCOVERIES & GENERATIONS
# ============================================================

class CivilizationRow(Base):
    __tablename__ = "civilizations"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    civ_key: Mapped[str] = mapped_column(String(48), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    governance: Mapped[str] = mapped_column(String(48), default="council")
    color: Mapped[str] = mapped_column(String(16), default="#e8a849")
    motto: Mapped[str] = mapped_column(String(160), default="")
    treasury: Mapped[float] = mapped_column(Float, default=120.0)
    culture_summary: Mapped[str] = mapped_column(Text, default="")
    founded_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class CivilizationMemberRow(Base):
    __tablename__ = "civilization_members"
    __table_args__ = (UniqueConstraint("civilization_id", "character_id", name="uq_civ_member"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    civilization_id: Mapped[str] = mapped_column(ForeignKey("civilizations.id", ondelete="CASCADE"), index=True)
    character_id: Mapped[str] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), index=True)
    role: Mapped[str] = mapped_column(String(32), default="citizen")


class TerritoryRow(Base):
    __tablename__ = "territories"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    civilization_id: Mapped[str] = mapped_column(ForeignKey("civilizations.id", ondelete="CASCADE"), index=True)
    region_id: Mapped[str] = mapped_column(ForeignKey("world_regions.id", ondelete="CASCADE"), index=True)
    control_strength: Mapped[float] = mapped_column(Float, default=1.0)


class DiplomacyRow(Base):
    __tablename__ = "diplomacy"
    __table_args__ = (UniqueConstraint("timeline_id", "civ_a_id", "civ_b_id", name="uq_civ_diplomacy"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    civ_a_id: Mapped[str] = mapped_column(ForeignKey("civilizations.id", ondelete="CASCADE"))
    civ_b_id: Mapped[str] = mapped_column(ForeignKey("civilizations.id", ondelete="CASCADE"))
    stance: Mapped[str] = mapped_column(String(24), default="neutral")  # allied|trade_pact|neutral|tense|rival
    trust: Mapped[float] = mapped_column(Float, default=55.0)
    trade_agreement: Mapped[bool] = mapped_column(Boolean, default=False)
    knowledge_exchange: Mapped[bool] = mapped_column(Boolean, default=False)
    last_event_summary: Mapped[str] = mapped_column(Text, default="")


class WeatherHistoryRow(Base):
    __tablename__ = "weather_history"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    sim_time_min: Mapped[float] = mapped_column(Float, nullable=False)
    season: Mapped[str] = mapped_column(String(24), nullable=False)
    condition: Mapped[str] = mapped_column(String(24), nullable=False)
    temperature_c: Mapped[float] = mapped_column(Float, nullable=False)
    wind_kph: Mapped[float] = mapped_column(Float, nullable=False)
    crop_modifier: Mapped[float] = mapped_column(Float, default=1.0)


class DiscoveryRow(Base):
    """Feature 19: Collective knowledge & discoveries."""
    __tablename__ = "discoveries"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    civilization_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    key: Mapped[str] = mapped_column(String(48), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(String(32), default="technology")  # agriculture|craft|medicine|architecture|social
    description: Mapped[str] = mapped_column(Text, default="")
    discoverer_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    effect_summary: Mapped[str] = mapped_column(String(200), default="")
    discovered_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class DiscoveryTransmissionRow(Base):
    __tablename__ = "discovery_transmissions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    discovery_id: Mapped[str] = mapped_column(ForeignKey("discoveries.id", ondelete="CASCADE"), index=True)
    from_character_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    to_character_id: Mapped[str] = mapped_column(String(64), nullable=False)
    sim_time_min: Mapped[float] = mapped_column(Float, default=0.0)


class FamilyRow(Base):
    """Feature 16: Families & Generational trees (separate from friendship)."""
    __tablename__ = "families"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    surname: Mapped[str] = mapped_column(String(64), nullable=False)
    founded_sim_time: Mapped[float] = mapped_column(Float, default=0.0)
    motto: Mapped[str] = mapped_column(String(160), default="")


class FamilyRelationshipRow(Base):
    __tablename__ = "family_relationships"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    family_id: Mapped[str | None] = mapped_column(ForeignKey("families.id", ondelete="SET NULL"), nullable=True)
    from_character_id: Mapped[str] = mapped_column(String(64), nullable=False)
    to_character_id: Mapped[str] = mapped_column(String(64), nullable=False)
    relation_type: Mapped[str] = mapped_column(String(24), nullable=False)  # parent|child|sibling|partner|extended


class LegacyRecordRow(Base):
    """Feature 17: Aging, departure & preserved historical legacy."""
    __tablename__ = "legacy_records"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    character_id: Mapped[str] = mapped_column(String(64), nullable=False)
    character_name: Mapped[str] = mapped_column(String(120), nullable=False)
    profession: Mapped[str] = mapped_column(String(48), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    achievements_json: Mapped[list] = mapped_column(JSON, default=list)
    inherited_knowledge_json: Mapped[list] = mapped_column(JSON, default=list)
    recorded_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


# ============================================================
# EXPERIMENTS, CAUSALITY, RESEARCH LAB, AI LOGS & INTERVENTIONS
# ============================================================

class CausalLinkRow(Base):
    """Feature 25: Causal Time Machine event-relationship graph."""
    __tablename__ = "causal_links"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    cause_event_id: Mapped[str] = mapped_column(ForeignKey("world_events.id", ondelete="CASCADE"), index=True)
    effect_event_id: Mapped[str] = mapped_column(ForeignKey("world_events.id", ondelete="CASCADE"), index=True)
    link_kind: Mapped[str] = mapped_column(String(24), default="recorded_cause")  # recorded_cause|consequence|inferred|hypothesis
    confidence: Mapped[float] = mapped_column(Float, default=1.0)
    note: Mapped[str] = mapped_column(String(240), default="")


class ExperimentRow(Base):
    """Feature 24: Reproducible Experiment Creator."""
    __tablename__ = "experiments"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    hypothesis: Mapped[str] = mapped_column(Text, default="")
    base_world_id: Mapped[str] = mapped_column(String(48), nullable=False)
    base_snapshot_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    duration_sim_minutes: Mapped[int] = mapped_column(Integer, default=480)
    num_runs: Mapped[int] = mapped_column(Integer, default=2)
    status: Mapped[str] = mapped_column(String(24), default="draft")  # draft|running|completed|failed
    config_json: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[float] = mapped_column(Float, default=_now)


class ExperimentVariableRow(Base):
    __tablename__ = "experiment_variables"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    experiment_id: Mapped[str] = mapped_column(ForeignKey("experiments.id", ondelete="CASCADE"), index=True)
    variable_key: Mapped[str] = mapped_column(String(64), nullable=False)
    label: Mapped[str] = mapped_column(String(120), nullable=False)
    values_json: Mapped[list] = mapped_column(JSON, default=list)


class ExperimentRunRow(Base):
    __tablename__ = "experiment_runs"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    experiment_id: Mapped[str] = mapped_column(ForeignKey("experiments.id", ondelete="CASCADE"), index=True)
    timeline_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    run_index: Mapped[int] = mapped_column(Integer, default=0)
    seed: Mapped[int] = mapped_column(Integer, default=42)
    assigned_vars_json: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[str] = mapped_column(String(24), default="pending")
    started_at: Mapped[float] = mapped_column(Float, default=_now)
    completed_at: Mapped[float | None] = mapped_column(Float, nullable=True)


class ExperimentMetricRow(Base):
    __tablename__ = "experiment_metrics"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("experiment_runs.id", ondelete="CASCADE"), index=True)
    metric_key: Mapped[str] = mapped_column(String(64), nullable=False)
    metric_value: Mapped[float] = mapped_column(Float, nullable=False)
    recorded_sim_time: Mapped[float] = mapped_column(Float, default=0.0)


class ResearchReportRow(Base):
    """Feature 22: Read-only Autonomous AI Research Lab reports."""
    __tablename__ = "research_reports"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    category: Mapped[str] = mapped_column(String(32), default="overview")  # overview|economy|social|anomalies|comparison
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    summary: Mapped[str] = mapped_column(Text, default="")
    findings_json: Mapped[list] = mapped_column(JSON, default=list)
    evidence_refs_json: Mapped[list] = mapped_column(JSON, default=list)
    recommendations_json: Mapped[list] = mapped_column(JSON, default=list)
    created_sim_time: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[float] = mapped_column(Float, default=_now)


class ResearchHypothesisRow(Base):
    __tablename__ = "research_hypotheses"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    statement: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="unverified")  # unverified|supported|refuted|observing
    confidence: Mapped[float] = mapped_column(Float, default=0.4)
    evidence_json: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[float] = mapped_column(Float, default=_now)


class AIProviderProfileRow(Base):
    """Multiple configurable OpenAI-compatible model profiles (secrets never sent to frontend)."""
    __tablename__ = "ai_provider_profiles"
    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    role: Mapped[str] = mapped_column(String(32), default="decision")  # decision|conversation|summary|research|civilization
    api_base_url: Mapped[str] = mapped_column(String(255), default="")
    api_key: Mapped[str] = mapped_column(Text, default="")
    model_name: Mapped[str] = mapped_column(String(120), default="")
    temperature: Mapped[float] = mapped_column(Float, default=0.7)
    max_tokens: Mapped[int] = mapped_column(Integer, default=360)
    request_timeout_s: Mapped[float] = mapped_column(Float, default=20.0)
    max_concurrency: Mapped[int] = mapped_column(Integer, default=2)
    decision_cooldown_s: Mapped[float] = mapped_column(Float, default=18.0)
    enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)


class AIRequestLogRow(Base):
    __tablename__ = "ai_request_logs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    profile_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    character_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    task_kind: Mapped[str] = mapped_column(String(32), nullable=False)
    model_name: Mapped[str] = mapped_column(String(120), default="")
    status: Mapped[str] = mapped_column(String(24), nullable=False)  # ok|fallback|error
    latency_ms: Mapped[float] = mapped_column(Float, default=0.0)
    prompt_tokens: Mapped[int] = mapped_column(Integer, default=0)
    completion_tokens: Mapped[int] = mapped_column(Integer, default=0)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[float] = mapped_column(Float, default=_now)


class InterventionLogRow(Base):
    """Feature 13: Audited God Mode / Observer interventions."""
    __tablename__ = "intervention_logs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timeline_id: Mapped[str] = mapped_column(ForeignKey("timelines.id", ondelete="CASCADE"), index=True)
    action_type: Mapped[str] = mapped_column(String(48), nullable=False)
    target_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    parameters_json: Mapped[dict] = mapped_column(JSON, default=dict)
    sim_time_min: Mapped[float] = mapped_column(Float, default=0.0)
    note: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[float] = mapped_column(Float, default=_now)
