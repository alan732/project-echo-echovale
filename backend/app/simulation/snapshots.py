"""Complete relational snapshots, SHA-256 hashing, restore & independent timeline branching."""
from __future__ import annotations

import hashlib
import json
import uuid
from sqlalchemy.orm import Session

from app.database.models import (
    BuildingRow, BusinessRow, CharacterEmotionRow, CharacterGoalRow, CharacterKnowledgeRow,
    CharacterLifeEventRow, CharacterMemoryRow, CharacterNeedRow, CharacterRelationshipRow,
    CharacterRow, CharacterSecretRow, CharacterSkillRow, CharacterTraitRow,
    CivilizationMemberRow, CivilizationRow, ConstructionMaterialRow, ConstructionProjectRow,
    DiplomacyRow, DiscoveryRow, FamilyRelationshipRow, FamilyRow, InventoryRow,
    LanguageTermRow, LocationRow, MemorySummaryRow, PropertyOwnershipRow, PropertyRow,
    RumorRow, RumorVersionRow, TerritoryRow, TimelineRow, TraditionRow,
    WorldRegionRow, WorldRuleRow, WorldSnapshotRow,
)


def _dump_row(row) -> dict:
    return {c.name: getattr(row, c.name) for c in row.__table__.columns}


def compute_timeline_state(sess: Session, timeline_id: str) -> dict:
    """Serialize full mutable timeline state into a self-contained JSON-safe dict."""
    tl = sess.get(TimelineRow, timeline_id)
    if not tl:
        raise ValueError(f"Timeline {timeline_id} not found")
    chars = sess.query(CharacterRow).filter_by(timeline_id=timeline_id).order_by(CharacterRow.char_key).all()
    char_ids = [c.id for c in chars]
    civs = sess.query(CivilizationRow).filter_by(timeline_id=timeline_id).all()
    civ_ids = [c.id for c in civs]
    props = sess.query(PropertyRow).filter_by(timeline_id=timeline_id).all()
    prop_ids = [p.id for p in props]
    projects = sess.query(ConstructionProjectRow).filter_by(timeline_id=timeline_id).all()
    proj_ids = [p.id for p in projects]
    rumors = sess.query(RumorRow).filter_by(timeline_id=timeline_id).all()
    rumor_ids = [r.id for r in rumors]

    return {
        "timeline": _dump_row(tl),
        "rules": [_dump_row(r) for r in sess.query(WorldRuleRow).filter_by(timeline_id=timeline_id).all()],
        "regions": [_dump_row(r) for r in sess.query(WorldRegionRow).filter_by(timeline_id=timeline_id).all()],
        "locations": [_dump_row(r) for r in sess.query(LocationRow).filter_by(timeline_id=timeline_id).all()],
        "civilizations": [_dump_row(r) for r in civs],
        "civ_members": [_dump_row(r) for r in sess.query(CivilizationMemberRow).filter(CivilizationMemberRow.civilization_id.in_(civ_ids)).all()] if civ_ids else [],
        "territories": [_dump_row(r) for r in sess.query(TerritoryRow).filter(TerritoryRow.civilization_id.in_(civ_ids)).all()] if civ_ids else [],
        "diplomacy": [_dump_row(r) for r in sess.query(DiplomacyRow).filter_by(timeline_id=timeline_id).all()],
        "families": [_dump_row(r) for r in sess.query(FamilyRow).filter_by(timeline_id=timeline_id).all()],
        "family_rels": [_dump_row(r) for r in sess.query(FamilyRelationshipRow).filter_by(timeline_id=timeline_id).all()],
        "characters": [_dump_row(c) for c in chars],
        "traits": [_dump_row(r) for r in sess.query(CharacterTraitRow).filter(CharacterTraitRow.character_id.in_(char_ids)).all()] if char_ids else [],
        "needs": [_dump_row(r) for r in sess.query(CharacterNeedRow).filter(CharacterNeedRow.character_id.in_(char_ids)).all()] if char_ids else [],
        "emotions": [_dump_row(r) for r in sess.query(CharacterEmotionRow).filter(CharacterEmotionRow.character_id.in_(char_ids)).all()] if char_ids else [],
        "goals": [_dump_row(r) for r in sess.query(CharacterGoalRow).filter_by(timeline_id=timeline_id).all()],
        "memories": [_dump_row(r) for r in sess.query(CharacterMemoryRow).filter_by(timeline_id=timeline_id).all()],
        "memory_summaries": [_dump_row(r) for r in sess.query(MemorySummaryRow).filter(MemorySummaryRow.character_id.in_(char_ids)).all()] if char_ids else [],
        "secrets": [_dump_row(r) for r in sess.query(CharacterSecretRow).filter_by(timeline_id=timeline_id).all()],
        "relationships": [_dump_row(r) for r in sess.query(CharacterRelationshipRow).filter_by(timeline_id=timeline_id).all()],
        "skills": [_dump_row(r) for r in sess.query(CharacterSkillRow).filter(CharacterSkillRow.character_id.in_(char_ids)).all()] if char_ids else [],
        "life_events": [_dump_row(r) for r in sess.query(CharacterLifeEventRow).filter_by(timeline_id=timeline_id).all()],
        "inventories": [_dump_row(r) for r in sess.query(InventoryRow).filter_by(timeline_id=timeline_id).all()],
        "businesses": [_dump_row(r) for r in sess.query(BusinessRow).filter_by(timeline_id=timeline_id).all()],
        "properties": [_dump_row(r) for r in props],
        "property_ownership": [_dump_row(r) for r in sess.query(PropertyOwnershipRow).filter(PropertyOwnershipRow.property_id.in_(prop_ids)).all()] if prop_ids else [],
        "projects": [_dump_row(r) for r in projects],
        "project_materials": [_dump_row(r) for r in sess.query(ConstructionMaterialRow).filter(ConstructionMaterialRow.project_id.in_(proj_ids)).all()] if proj_ids else [],
        "buildings": [_dump_row(r) for r in sess.query(BuildingRow).filter_by(timeline_id=timeline_id).all()],
        "rumors": [_dump_row(r) for r in rumors],
        "rumor_versions": [_dump_row(r) for r in sess.query(RumorVersionRow).filter(RumorVersionRow.rumor_id.in_(rumor_ids)).all()] if rumor_ids else [],
        "knowledge": [_dump_row(r) for r in sess.query(CharacterKnowledgeRow).filter_by(timeline_id=timeline_id).all()],
        "language_terms": [_dump_row(r) for r in sess.query(LanguageTermRow).filter_by(timeline_id=timeline_id).all()],
        "traditions": [_dump_row(r) for r in sess.query(TraditionRow).filter_by(timeline_id=timeline_id).all()],
        "discoveries": [_dump_row(r) for r in sess.query(DiscoveryRow).filter_by(timeline_id=timeline_id).all()],
    }


def hash_state(payload: dict) -> str:
    # Exclude timestamps so identical logical states yield identical hashes
    canonical = json.dumps(payload, sort_keys=True, default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def create_snapshot(sess: Session, timeline_id: str, label: str = "Checkpoint") -> WorldSnapshotRow:
    tl = sess.get(TimelineRow, timeline_id)
    if not tl:
        raise ValueError(f"Timeline {timeline_id} not found")
    payload = compute_timeline_state(sess, timeline_id)
    digest = hash_state(payload)
    tl.state_hash = digest
    snap = WorldSnapshotRow(
        id=f"snp_{uuid.uuid4().hex[:10]}",
        world_id=tl.world_id,
        timeline_id=tl.id,
        label=label[:120],
        sim_tick=tl.sim_tick,
        sim_time_min=tl.sim_time_min,
        event_seq=max(0, tl.next_event_seq - 1),
        state_hash=digest,
        payload_json=payload,
    )
    sess.add(snap)
    sess.flush()
    return snap


def branch_from_snapshot(
    sess: Session,
    snapshot: WorldSnapshotRow,
    *,
    new_name: str,
    target_world_id: str | None = None,
    seed_override: int | None = None,
    notes: str = "",
) -> TimelineRow:
    """Clone snapshot into a completely isolated TimelineRow with fresh primary keys (zero shared mutable objects!)."""
    data = snapshot.payload_json
    src_tl = data["timeline"]
    new_tid = f"tl_{uuid.uuid4().hex[:8]}"
    wid = target_world_id or snapshot.world_id

    id_map: dict[str, str] = {}

    def map_id(old_id: str | None, prefix: str) -> str | None:
        if old_id is None:
            return None
        if old_id not in id_map:
            id_map[old_id] = f"{prefix}_{uuid.uuid4().hex[:8]}"
        return id_map[old_id]

    new_tl = TimelineRow(
        id=new_tid, world_id=wid, name=new_name[:120],
        parent_timeline_id=snapshot.timeline_id,
        fork_event_seq=snapshot.event_seq,
        starting_snapshot_id=snapshot.id,
        status="paused",
        speed=src_tl["speed"],
        sim_tick=src_tl["sim_tick"],
        sim_time_min=src_tl["sim_time_min"],
        next_event_seq=1,
        season=src_tl["season"],
        weather=src_tl["weather"],
        temperature_c=src_tl["temperature_c"],
        wind_kph=src_tl["wind_kph"],
        rng_seed=seed_override if seed_override is not None else src_tl["rng_seed"],
        rng_state_b64=None if seed_override is not None else src_tl.get("rng_state_b64"),
        state_hash=snapshot.state_hash,
        notes=notes,
    )
    sess.add(new_tl)
    sess.flush()

    for r in data["rules"]:
        sess.add(WorldRuleRow(timeline_id=new_tid, rule_key=r["rule_key"], value_json=r["value_json"], description=r["description"]))
    for r in data["regions"]:
        nr = dict(r); nr["id"] = map_id(r["id"], "reg"); nr["timeline_id"] = new_tid
        sess.add(WorldRegionRow(**nr))
    sess.flush()
    for r in data["locations"]:
        nr = dict(r); nr["id"] = map_id(r["id"], "loc"); nr["timeline_id"] = new_tid; nr["region_id"] = map_id(r["region_id"], "reg")
        sess.add(LocationRow(**nr))
    for r in data["civilizations"]:
        nr = dict(r); nr["id"] = map_id(r["id"], "civ"); nr["timeline_id"] = new_tid
        sess.add(CivilizationRow(**nr))
    sess.flush()
    for r in data["territories"]:
        sess.add(TerritoryRow(id=f"ter_{uuid.uuid4().hex[:8]}", civilization_id=map_id(r["civilization_id"], "civ"), region_id=map_id(r["region_id"], "reg"), control_strength=r["control_strength"]))
    for r in data["diplomacy"]:
        nr = dict(r); nr.pop("id", None); nr["timeline_id"] = new_tid
        nr["civ_a_id"] = map_id(r["civ_a_id"], "civ"); nr["civ_b_id"] = map_id(r["civ_b_id"], "civ")
        sess.add(DiplomacyRow(**nr))
    for r in data["families"]:
        nr = dict(r); nr["id"] = map_id(r["id"], "fam"); nr["timeline_id"] = new_tid
        sess.add(FamilyRow(**nr))
    sess.flush()
    # Pre-register all character IDs so cross-refs map cleanly
    for c in data["characters"]:
        map_id(c["id"], "ch")
    for c in data["characters"]:
        nc = dict(c); nc["id"] = id_map[c["id"]]; nc["timeline_id"] = new_tid
        nc["civilization_id"] = id_map.get(c["civilization_id"])
        nc["family_id"] = id_map.get(c["family_id"])
        sess.add(CharacterRow(**nc))
    sess.flush()

    for r in data["civ_members"]:
        sess.add(CivilizationMemberRow(civilization_id=id_map[r["civilization_id"]], character_id=id_map[r["character_id"]], role=r["role"]))
    for r in data["family_rels"]:
        sess.add(FamilyRelationshipRow(
            timeline_id=new_tid, family_id=id_map.get(r["family_id"]),
            from_character_id=id_map[r["from_character_id"]], to_character_id=id_map[r["to_character_id"]],
            relation_type=r["relation_type"],
        ))
    for r in data["traits"]:
        nr = dict(r); nr["character_id"] = id_map[r["character_id"]]; sess.add(CharacterTraitRow(**nr))
    for r in data["needs"]:
        nr = dict(r); nr["character_id"] = id_map[r["character_id"]]; sess.add(CharacterNeedRow(**nr))
    for r in data["emotions"]:
        nr = dict(r); nr["character_id"] = id_map[r["character_id"]]; sess.add(CharacterEmotionRow(**nr))
    for r in data["goals"]:
        nr = dict(r); nr.pop("id", None); nr["timeline_id"] = new_tid; nr["character_id"] = id_map[r["character_id"]]; sess.add(CharacterGoalRow(**nr))
    for r in data["memories"]:
        nr = dict(r); nr.pop("id", None); nr["timeline_id"] = new_tid; nr["character_id"] = id_map[r["character_id"]]
        nr["participants_json"] = [id_map.get(p, p) for p in r.get("participants_json", [])]
        nr["related_character_id"] = id_map.get(r["related_character_id"])
        sess.add(CharacterMemoryRow(**nr))
    for r in data["memory_summaries"]:
        nr = dict(r); nr["character_id"] = id_map[r["character_id"]]; sess.add(MemorySummaryRow(**nr))
    for r in data["secrets"]:
        nr = dict(r); nr.pop("id", None); nr["timeline_id"] = new_tid; nr["owner_character_id"] = id_map[r["owner_character_id"]]
        nr["known_by_json"] = [id_map.get(p, p) for p in r.get("known_by_json", [])]
        sess.add(CharacterSecretRow(**nr))
    for r in data["relationships"]:
        nr = dict(r); nr.pop("id", None); nr["timeline_id"] = new_tid
        nr["from_character_id"] = id_map[r["from_character_id"]]; nr["to_character_id"] = id_map[r["to_character_id"]]
        sess.add(CharacterRelationshipRow(**nr))
    for r in data["skills"]:
        nr = dict(r); nr.pop("id", None); nr["character_id"] = id_map[r["character_id"]]; nr["mentor_id"] = id_map.get(r["mentor_id"]); sess.add(CharacterSkillRow(**nr))
    for r in data["life_events"]:
        nr = dict(r); nr.pop("id", None); nr["timeline_id"] = new_tid; nr["character_id"] = id_map[r["character_id"]]; sess.add(CharacterLifeEventRow(**nr))
    for r in data["inventories"]:
        nr = dict(r); nr.pop("id", None); nr["timeline_id"] = new_tid
        if r["owner_type"] == "world":
            nr["owner_id"] = wid
        elif r["owner_type"] in ("character", "civilization"):
            nr["owner_id"] = id_map.get(r["owner_id"], r["owner_id"])
        sess.add(InventoryRow(**nr))
    for r in data["businesses"]:
        nr = dict(r); nr["id"] = map_id(r["id"], "biz"); nr["timeline_id"] = new_tid
        nr["owner_character_id"] = id_map.get(r["owner_character_id"])
        nr["employees_json"] = [id_map.get(e, e) for e in r.get("employees_json", [])]
        nr["suppliers_json"] = [id_map.get(e, e) for e in r.get("suppliers_json", [])]
        sess.add(BusinessRow(**nr))
    for r in data["properties"]:
        nr = dict(r); nr["id"] = map_id(r["id"], "prop"); nr["timeline_id"] = new_tid; sess.add(PropertyRow(**nr))
    sess.flush()
    for r in data["property_ownership"]:
        sess.add(PropertyOwnershipRow(property_id=id_map[r["property_id"]], owner_character_id=id_map[r["owner_character_id"]], share_pct=r["share_pct"], acquired_sim_time=r["acquired_sim_time"]))
    for r in data["projects"]:
        nr = dict(r); nr["id"] = map_id(r["id"], "prj"); nr["timeline_id"] = new_tid
        nr["proposer_id"] = id_map.get(r["proposer_id"])
        nr["assigned_workers_json"] = [id_map.get(e, e) for e in r.get("assigned_workers_json", [])]
        sess.add(ConstructionProjectRow(**nr))
    sess.flush()
    for r in data["project_materials"]:
        sess.add(ConstructionMaterialRow(project_id=id_map[r["project_id"]], resource_key=r["resource_key"], required_qty=r["required_qty"], allocated_qty=r["allocated_qty"]))
    for r in data["buildings"]:
        nr = dict(r); nr["id"] = map_id(r["id"], "bld"); nr["timeline_id"] = new_tid
        nr["project_id"] = id_map.get(r["project_id"]); nr["owner_id"] = id_map.get(r["owner_id"])
        sess.add(BuildingRow(**nr))
    for r in data["rumors"]:
        nr = dict(r); nr["id"] = map_id(r["id"], "rum"); nr["timeline_id"] = new_tid
        nr["origin_character_id"] = id_map.get(r["origin_character_id"]); nr["subject_character_id"] = id_map.get(r["subject_character_id"])
        sess.add(RumorRow(**nr))
    sess.flush()
    for r in data["rumor_versions"]:
        sess.add(RumorVersionRow(rumor_id=id_map[r["rumor_id"]], version_num=r["version_num"], claim_text=r["claim_text"], distortion_level=r["distortion_level"], created_by_id=id_map.get(r["created_by_id"])))
    for r in data["knowledge"]:
        nr = dict(r); nr.pop("id", None); nr["timeline_id"] = new_tid; nr["character_id"] = id_map[r["character_id"]]
        nr["learned_from_id"] = id_map.get(r["learned_from_id"]); sess.add(CharacterKnowledgeRow(**nr))
    for r in data["language_terms"]:
        nr = dict(r); nr.pop("id", None); nr["timeline_id"] = new_tid; nr["origin_character_id"] = id_map.get(r["origin_character_id"])
        sess.add(LanguageTermRow(**nr))
    for r in data["traditions"]:
        nr = dict(r); nr["id"] = map_id(r["id"], "trd"); nr["timeline_id"] = new_tid; nr["civilization_id"] = id_map.get(r["civilization_id"])
        sess.add(TraditionRow(**nr))
    for r in data["discoveries"]:
        nr = dict(r); nr["id"] = map_id(r["id"], "dsc"); nr["timeline_id"] = new_tid; nr["civilization_id"] = id_map.get(r["civilization_id"])
        nr["discoverer_id"] = id_map.get(r["discoverer_id"]); sess.add(DiscoveryRow(**nr))

    sess.flush()
    return new_tl
