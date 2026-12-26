"""Features 19, 20 & 21: Discoveries, Multiple Civilizations, Diplomacy & Procedural Region Expansion."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.core.rng import DeterministicRNG
from app.database.models import (
    CharacterKnowledgeRow, CharacterRow, CivilizationRow, DiplomacyRow,
    DiscoveryRow, DiscoveryTransmissionRow, TerritoryRow, WorldRegionRow,
)
from app.simulation.world_data import EXPANSION_REGION_TEMPLATES

DISCOVERY_POOL = [
    ("waterwheel_mill", "Brook Waterwheel Axle", "craft", "Uses stream current to boost workshop productivity."),
    ("storm_lanterns", "Stormproof Brass Lanterns", "craft", "Reduces night and storm fear across town paths."),
    ("herbal_salve", "Alpine Feverfew Salve", "medicine", "Improves recovery when energy drops low."),
    ("crop_rotation", "Four-Bed Crop Rotation", "agriculture", "Raises garden harvest efficiency by +20%."),
    ("masonry_arch", "Dry-Stone Arch Joinery", "architecture", "Cuts building material requirements on stone projects."),
    ("almanac_index", "Seasonal Pattern Ledger", "social", "Improves drought & storm preparedness."),
]


def maybe_make_discovery(sess: Session, timeline_id: str, char: CharacterRow, sim_time_min: float, rng: DeterministicRNG) -> DiscoveryRow | None:
    if char.profession not in ("Inventor", "Researcher", "Farmer", "Craftsman") and rng.random() > 0.25:
        return None
    existing_keys = {d.key for d in sess.query(DiscoveryRow).filter_by(timeline_id=timeline_id).all()}
    candidates = [d for d in DISCOVERY_POOL if d[0] not in existing_keys]
    if not candidates:
        return None
    key, name, cat, effect = rng.choice(candidates)
    disc = DiscoveryRow(
        id=f"dsc_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id, civilization_id=char.civilization_id,
        key=key, name=name, category=cat, description=f"Developed through sustained fieldwork by {char.name}.",
        discoverer_id=char.id, effect_summary=effect, discovered_sim_time=sim_time_min,
    )
    sess.add(disc)
    sess.flush()
    sess.add(CharacterKnowledgeRow(
        timeline_id=timeline_id, character_id=char.id, knowledge_key=key,
        category="discovery", confidence=1.0, learned_from_id=char.id, learned_sim_time=sim_time_min,
    ))
    sess.flush()
    return disc


def spread_discovery(sess: Session, timeline_id: str, sender: CharacterRow, receiver: CharacterRow, sim_time_min: float) -> DiscoveryRow | None:
    s_keys = [k.knowledge_key for k in sess.query(CharacterKnowledgeRow).filter_by(character_id=sender.id, category="discovery").all()]
    if not s_keys:
        return None
    r_keys = {k.knowledge_key for k in sess.query(CharacterKnowledgeRow).filter_by(character_id=receiver.id, category="discovery").all()}
    shareable = [k for k in s_keys if k not in r_keys]
    if not shareable:
        return None
    key = shareable[0]
    disc = sess.query(DiscoveryRow).filter_by(timeline_id=timeline_id, key=key).first()
    if not disc:
        return None
    sess.add(CharacterKnowledgeRow(
        timeline_id=timeline_id, character_id=receiver.id, knowledge_key=key,
        category="discovery", confidence=0.9, learned_from_id=sender.id, learned_sim_time=sim_time_min,
    ))
    sess.add(DiscoveryTransmissionRow(discovery_id=disc.id, from_character_id=sender.id, to_character_id=receiver.id, sim_time_min=sim_time_min))
    sess.flush()
    return disc


def expand_region(sess: Session, timeline_id: str, explorer_id: str | None, sim_time_min: float, rng: DeterministicRNG) -> WorldRegionRow | None:
    existing = {r.region_key for r in sess.query(WorldRegionRow).filter_by(timeline_id=timeline_id).all()}
    candidates = [t for t in EXPANSION_REGION_TEMPLATES if t[0] not in existing]
    if not candidates:
        return None
    rkey, rname, biome, climate, cx, cz, res = rng.choice(candidates)
    reg = WorldRegionRow(
        id=f"reg_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id, region_key=rkey,
        name=rname, biome=biome, climate=climate, center_x=cx, center_z=cz, radius=20.0,
        natural_resources_json=res, explored=True, discovered_by_id=explorer_id,
        discovered_sim_time=sim_time_min, settlement_score=round(rng.uniform(0.55, 0.88), 2),
    )
    sess.add(reg)
    sess.flush()
    return reg


def run_diplomacy_step(sess: Session, timeline_id: str, rng: DeterministicRNG) -> DiplomacyRow | None:
    dip = sess.query(DiplomacyRow).filter_by(timeline_id=timeline_id).first()
    if not dip:
        return None
    delta = rng.uniform(-2.0, 4.0)
    dip.trust = round(max(0.0, min(100.0, dip.trust + delta)), 1)
    if dip.trust >= 78:
        dip.stance = "allied"
        dip.knowledge_exchange = True
        dip.last_event_summary = "Mutual trust opened shared craft and almanac exchanges."
    elif dip.trust >= 58:
        dip.stance = "trade_pact"
        dip.trade_agreement = True
        dip.last_event_summary = "Steady caravan exchange continues across Sunstone Ridge."
    elif dip.trust < 38:
        dip.stance = "tense"
        dip.last_event_summary = "Price disagreements cooled cross-valley caravan talks."
    else:
        dip.stance = "neutral"
    sess.flush()
    return dip
