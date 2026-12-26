"""Complete REST API router powering all 13 Project Echo v1.0 navigation views."""
from __future__ import annotations

import os
import uuid
import psutil
from typing import Any, Literal, Optional

from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel, Field

from app.ai.provider import serialize_profile, test_profile_connection
from app.civilization.service import expand_region
from app.cognition.inner_world import disclose_secret, get_visible_secrets
from app.construction.service import propose_project
from app.database.models import (
    AIProviderProfileRow, AIRequestLogRow, BuildingRow, BusinessRow,
    CharacterEmotionRow, CharacterGoalRow, CharacterKnowledgeRow, CharacterLifeEventRow,
    CharacterMemoryRow, CharacterNeedRow, CharacterRelationshipRow, CharacterRow,
    CharacterSecretRow, CharacterSkillRow, CharacterTraitRow, CivilizationRow,
    ConstructionMaterialRow, ConstructionProjectRow, ConversationMessageRow, ConversationRow,
    DiplomacyRow, DiscoveryRow, ExperimentMetricRow, ExperimentRow, ExperimentRunRow,
    FamilyRelationshipRow, FamilyRow, InterventionLogRow, InventoryRow, LanguageTermRow,
    LegacyRecordRow, LocationRow, MemorySummaryRow, PropertyOwnershipRow, PropertyRow,
    ResearchHypothesisRow, ResearchReportRow, RumorRow, RumorTransmissionRow,
    RumorVersionRow, TimelineRow, TradeTransactionRow, TraditionRow, WeatherHistoryRow,
    WorldEventRow, WorldRegionRow, WorldRow, WorldSnapshotRow,
)
from app.economy.service import adjust_world_resource
from app.memories.service import record_memory, retrieve_memories
from app.research.lab import generate_research_report
from app.simulation.events import emit_event
from app.simulation.seed_data import seed_fresh_universe
from app.simulation.snapshots import branch_from_snapshot, create_snapshot
from app.simulation.world_data import BUILDING_CATALOGUE, LOCATIONS_BY_KEY
from app.social.service import observe_tradition
from app.timelines.service import causal_graph, compare_timelines

router = APIRouter(prefix="/api")


def _kernel(request: Request):
    return request.app.state.kernel


def _active_tl(sess, request: Request) -> TimelineRow:
    tid = _kernel(request).active_timeline_id
    tl = sess.get(TimelineRow, tid)
    if not tl:
        raise HTTPException(404, "Active timeline not found")
    return tl


# ---------- Health & System Metrics ----------

@router.get("/health")
async def health(request: Request):
    k = _kernel(request)
    return {"status": "ok", "service": "project-echo-v1", "active_timeline_id": k.active_timeline_id}


@router.get("/metrics")
async def system_metrics(request: Request):
    k = _kernel(request)
    db_file = k.settings.db_file_path
    db_bytes = db_file.stat().st_size if db_file.exists() else 0
    proc = psutil.Process(os.getpid())
    with k.db.session() as sess:
        ai_calls = sess.query(AIRequestLogRow).count()
        logs = sess.query(AIRequestLogRow).all()
        tokens_in = sum(l.prompt_tokens for l in logs)
        tokens_out = sum(l.completion_tokens for l in logs)
        errors = sum(1 for l in logs if l.status == "error")
        ev_count = sess.query(WorldEventRow).filter_by(timeline_id=k.active_timeline_id).count()
    return {
        "cpu_pct": psutil.cpu_percent(interval=None),
        "ram_mb": round(proc.memory_info().rss / (1024 * 1024), 1),
        "system_ram_pct": psutil.virtual_memory().percent,
        "db_size_kb": round(db_bytes / 1024, 1),
        "tick_latency_ms": k._last_tick_ms,
        "ai_queue_depth": k.ai_queue.depth,
        "ai_active_requests": k.ai_queue.active,
        "ai_total_calls": ai_calls,
        "ai_tokens_prompt": tokens_in,
        "ai_tokens_completion": tokens_out,
        "ai_errors": errors,
        "timeline_events": ev_count,
    }


# ---------- World & Controls ----------

@router.get("/world")
async def get_world(request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        return k.serialize_snapshot(sess, k.active_timeline_id)


@router.get("/locations")
async def get_locations():
    return {"locations": list(LOCATIONS_BY_KEY.values()), "building_catalogue": BUILDING_CATALOGUE}


class SpeedReq(BaseModel):
    speed: Literal[1, 5, 20]


@router.post("/simulation/start")
@router.post("/simulation/resume")
async def sim_resume(request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        tl = _active_tl(sess, request)
        tl.status = "running"
        return k.serialize_snapshot(sess, tl.id)


@router.post("/simulation/pause")
async def sim_pause(request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        tl = _active_tl(sess, request)
        tl.status = "paused"
        return k.serialize_snapshot(sess, tl.id)


@router.post("/simulation/speed")
async def sim_speed(payload: SpeedReq, request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        tl = _active_tl(sess, request)
        tl.speed = payload.speed
        return k.serialize_snapshot(sess, tl.id)


@router.post("/simulation/step")
async def sim_step(request: Request, minutes: float = Query(default=15.0, ge=1.0, le=1440.0)):
    k = _kernel(request)
    with k.db.session() as sess:
        tl = _active_tl(sess, request)
        k.step_timeline(sess, tl, minutes, allow_ai=False)
        return k.serialize_snapshot(sess, tl.id)


# ---------- Residents, Memories, Secrets & Direct Chat ----------

@router.get("/residents/{character_id}")
async def get_resident_detail(character_id: str, request: Request, include_secrets: bool = Query(default=False)):
    k = _kernel(request)
    with k.db.session() as sess:
        c = sess.get(CharacterRow, character_id)
        if not c:
            raise HTTPException(404, "Resident not found")
        t = sess.get(CharacterTraitRow, c.id)
        n = sess.get(CharacterNeedRow, c.id)
        e = sess.get(CharacterEmotionRow, c.id)
        msum = sess.get(MemorySummaryRow, c.id)
        skills = sess.query(CharacterSkillRow).filter_by(character_id=c.id).all()
        goals = sess.query(CharacterGoalRow).filter_by(character_id=c.id).all()
        rels = sess.query(CharacterRelationshipRow).filter_by(from_character_id=c.id).all()
        life = sess.query(CharacterLifeEventRow).filter_by(character_id=c.id).order_by(CharacterLifeEventRow.id.desc()).limit(15).all()
        mems = retrieve_memories(sess, c.id, _active_tl(sess, request).sim_time_min, limit=14)
        secrets = get_visible_secrets(sess, c.timeline_id, None if include_secrets else c.id)
        own_secrets = [s for s in secrets if s.owner_character_id == c.id]
        convs = (
            sess.query(ConversationRow)
            .filter_by(timeline_id=c.timeline_id)
            .order_by(ConversationRow.started_sim_time.desc())
            .limit(20)
            .all()
        )
        char_convs = [cv for cv in convs if c.id in (cv.participants_json or [])]
        messages_out = []
        for cv in char_convs[:5]:
            msgs = sess.query(ConversationMessageRow).filter_by(conversation_id=cv.id).order_by(ConversationMessageRow.id.asc()).all()
            messages_out.append({
                "conversation_id": cv.id, "is_observer_chat": cv.is_observer_chat, "tone": cv.tone,
                "messages": [{"speaker": m.speaker_name, "content": m.content, "sim_time": m.sim_time_min} for m in msgs],
            })
        return {
            "id": c.id, "char_key": c.char_key, "name": c.name, "profession": c.profession, "bio": c.bio,
            "age_years": round(c.age_days / 365.0, 1), "life_stage": c.life_stage, "is_alive": c.is_alive,
            "currency": c.currency, "current_location": c.current_location, "activity_label": c.activity_label,
            "intent_summary": c.intent_summary, "last_decision_source": c.last_decision_source,
            "values": c.personal_values_json, "motivations": c.motivations_json, "appearance": c.appearance_json,
            "traits": {col.name: getattr(t, col.name) for col in t.__table__.columns if col.name != "character_id"} if t else {},
            "needs": {col.name: getattr(n, col.name) for col in n.__table__.columns if col.name != "character_id"} if n else {},
            "emotions": {col.name: getattr(e, col.name) for col in e.__table__.columns if col.name != "character_id"} if e else {},
            "goals": [{"horizon": g.horizon, "description": g.description, "progress": g.progress, "status": g.status} for g in goals],
            "skills": [{"key": s.skill_key, "level": s.level, "xp": s.xp} for s in skills],
            "memory_summary": msum.summary_text if msum else "",
            "key_promises": msum.key_promises_json if msum else [],
            "memories": mems,
            "secrets": [{"id": s.id, "category": s.category, "title": s.title, "content": s.content, "disclosed": s.disclosed, "known_by": s.known_by_json} for s in own_secrets],
            "relationships": [
                {
                    "to_id": r.to_character_id, "trust": r.trust, "affinity": r.affinity, "familiarity": r.familiarity,
                    "respect": r.respect, "suspicion": r.suspicion, "gratitude": r.gratitude, "label": r.label,
                    "shared_experiences_count": r.shared_experiences_count, "recent_experiences": r.recent_experiences_json,
                }
                for r in rels
            ],
            "life_events": [{"type": l.event_type, "summary": l.summary, "sim_time": l.sim_time_min} for l in life],
            "recent_conversations": messages_out,
        }


class ChatReq(BaseModel):
    message: str = Field(min_length=1, max_length=320)


@router.post("/residents/{character_id}/chat")
async def resident_chat(character_id: str, payload: ChatReq, request: Request):
    k = _kernel(request)
    try:
        return await k.chat_with_resident(k.active_timeline_id, character_id, payload.message)
    except ValueError as e:
        raise HTTPException(404, str(e))


@router.get("/memories")
async def search_memories(request: Request, character_id: Optional[str] = None, event_type: Optional[str] = None, limit: int = Query(default=60, le=200)):
    k = _kernel(request)
    with k.db.session() as sess:
        q = sess.query(CharacterMemoryRow).filter_by(timeline_id=k.active_timeline_id)
        if character_id:
            q = q.filter_by(character_id=character_id)
        if event_type:
            q = q.filter_by(event_type=event_type)
        rows = q.order_by(CharacterMemoryRow.created_sim_time.desc()).limit(limit).all()
        chars = {c.id: c.name for c in sess.query(CharacterRow).filter_by(timeline_id=k.active_timeline_id).all()}
        return {
            "memories": [
                {
                    "id": m.id, "character_id": m.character_id, "character_name": chars.get(m.character_id, m.character_id),
                    "event_type": m.event_type, "summary": m.summary, "importance": m.importance,
                    "emotional_significance": m.emotional_significance, "confidence": m.confidence,
                    "memory_strength": m.memory_strength, "recall_count": m.recall_count,
                    "source_event_id": m.source_event_id, "created_sim_time": m.created_sim_time,
                }
                for m in rows
            ]
        }


# ---------- Social Network, Rumors, Language & Culture ----------

@router.get("/social")
async def get_social_overview(request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        tl = _active_tl(sess, request)
        chars = sess.query(CharacterRow).filter_by(timeline_id=tl.id).all()
        cmap = {c.id: c for c in chars}
        rels = sess.query(CharacterRelationshipRow).filter_by(timeline_id=tl.id).all()
        seen = set()
        edges = []
        rmap = {(r.from_character_id, r.to_character_id): r for r in rels}
        for r in rels:
            pair = tuple(sorted((r.from_character_id, r.to_character_id)))
            if pair in seen:
                continue
            seen.add(pair)
            rev = rmap.get((pair[1], pair[0]))
            trust = round((r.trust + (rev.trust if rev else r.trust)) / 2, 1)
            aff = round((r.affinity + (rev.affinity if rev else r.affinity)) / 2, 1)
            fam = round((r.familiarity + (rev.familiarity if rev else r.familiarity)) / 2, 1)
            res = round((r.respect + (rev.respect if rev else r.respect)) / 2, 1)
            sus = round((r.suspicion + (rev.suspicion if rev else r.suspicion)) / 2, 1)
            grat = round((r.gratitude + (rev.gratitude if rev else r.gratitude)) / 2, 1)
            strength = round(0.30 * trust + 0.25 * aff + 0.20 * fam + 0.25 * res, 1)
            edges.append({
                "source": pair[0], "target": pair[1], "strength": strength, "trust": trust,
                "affinity": aff, "familiarity": fam, "respect": res, "suspicion": sus, "gratitude": grat,
                "label": r.label, "shared_experiences_count": r.shared_experiences_count,
                "recent_experiences": r.recent_experiences_json,
            })
        rumors = sess.query(RumorRow).filter_by(timeline_id=tl.id).order_by(RumorRow.created_sim_time.desc()).limit(25).all()
        rumor_list = []
        for rm in rumors:
            vers = sess.query(RumorVersionRow).filter_by(rumor_id=rm.id).order_by(RumorVersionRow.version_num.asc()).all()
            txs = sess.query(RumorTransmissionRow).filter_by(rumor_id=rm.id).order_by(RumorTransmissionRow.id.desc()).limit(10).all()
            rumor_list.append({
                "id": rm.id, "origin": cmap[rm.origin_character_id].name if rm.origin_character_id in cmap else "Unknown",
                "original_claim": rm.original_claim, "truth_value": rm.truth_value, "spread_count": rm.spread_count,
                "versions": [{"version": v.version_num, "claim": v.claim_text, "distortion": v.distortion_level} for v in vers],
                "transmissions": [
                    {
                        "from": cmap[t.from_character_id].name if t.from_character_id in cmap else t.from_character_id,
                        "to": cmap[t.to_character_id].name if t.to_character_id in cmap else t.to_character_id,
                        "accepted": t.accepted, "withheld": t.withheld, "source_trust": t.source_trust,
                    }
                    for t in txs
                ],
            })
        terms = sess.query(LanguageTermRow).filter_by(timeline_id=tl.id).order_by(LanguageTermRow.adoption_count.desc()).all()
        traditions = sess.query(TraditionRow).filter_by(timeline_id=tl.id).all()
        return {
            "nodes": [{"id": c.id, "name": c.name, "profession": c.profession, "color": c.appearance_json.get("primary_color", "#475573")} for c in chars],
            "edges": edges,
            "rumors": rumor_list,
            "language_terms": [{"term": t.term, "meaning": t.meaning, "category": t.category, "adoption_count": t.adoption_count} for t in terms],
            "traditions": [{"id": t.id, "name": t.name, "category": t.category, "description": t.description, "adoption_rate": t.adoption_rate, "times_observed": t.times_observed} for t in traditions],
        }


# ---------- Economy, Businesses, Property & Construction ----------

@router.get("/economy")
async def get_economy(request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        tl = _active_tl(sess, request)
        invs = sess.query(InventoryRow).filter_by(timeline_id=tl.id, owner_type="world").all()
        bizs = sess.query(BusinessRow).filter_by(timeline_id=tl.id).all()
        props = sess.query(PropertyRow).filter_by(timeline_id=tl.id).all()
        owners = sess.query(PropertyOwnershipRow).all()
        omap = {o.property_id: o.owner_character_id for o in owners}
        chars = {c.id: c.name for c in sess.query(CharacterRow).filter_by(timeline_id=tl.id).all()}
        txs = sess.query(TradeTransactionRow).filter_by(timeline_id=tl.id).order_by(TradeTransactionRow.id.desc()).limit(35).all()
        projects = sess.query(ConstructionProjectRow).filter_by(timeline_id=tl.id).order_by(ConstructionProjectRow.started_sim_time.desc()).all()
        proj_out = []
        for p in projects:
            mats = sess.query(ConstructionMaterialRow).filter_by(project_id=p.id).all()
            proj_out.append({
                "id": p.id, "name": p.name, "building_type": p.building_type, "stage": p.stage,
                "progress_pct": p.progress_pct, "reason": p.reason,
                "materials": [{"resource": m.resource_key, "required": m.required_qty, "allocated": m.allocated_qty} for m in mats],
            })
        blds = sess.query(BuildingRow).filter_by(timeline_id=tl.id).all()
        return {
            "resources": [{"key": i.resource_key, "quantity": i.quantity, "max_capacity": i.max_capacity, "market_price": i.market_price} for i in invs],
            "businesses": [{"id": b.id, "name": b.name, "type": b.business_type, "owner": chars.get(b.owner_character_id, "Town"), "treasury": b.treasury, "income": b.total_income, "expenses": b.total_expenses, "produces": b.produces_resource} for b in bizs],
            "properties": [{"id": p.id, "name": p.name, "type": p.property_type, "location": p.location_id, "value": p.estimated_value, "owner": chars.get(omap.get(p.id, ""), "Commons")} for p in props],
            "trades": [{"id": t.id, "buyer": chars.get(t.buyer_id, t.buyer_id), "resource": t.resource_key, "qty": t.quantity, "price": t.unit_price, "total": t.total_currency, "reason": t.reason, "sim_time": t.sim_time_min} for t in txs],
            "projects": proj_out,
            "buildings": [{"id": b.id, "name": b.name, "type": b.building_type, "location": b.location_id, "note": b.historical_note} for b in blds],
            "catalogue": BUILDING_CATALOGUE,
        }


class ProposeBuildReq(BaseModel):
    building_type: str
    reason: str = "Community expansion"


@router.post("/construction/propose")
async def api_propose_build(payload: ProposeBuildReq, request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        tl = _active_tl(sess, request)
        builder = sess.query(CharacterRow).filter_by(timeline_id=tl.id, profession="Builder", is_alive=True).first()
        try:
            proj = propose_project(sess, tl.id, payload.building_type, builder, payload.reason, tl.sim_time_min)
        except ValueError as e:
            raise HTTPException(400, str(e))
        emit_event(sess, tl, event_type="PROJECT_PROPOSED", category="construction", title=f"Proposed {proj.name}", details=proj.reason, location_id=proj.location_id, source_mode="observer", importance=7)
        return {"id": proj.id, "name": proj.name, "stage": proj.stage}


# ---------- Civilizations, Regions, Discoveries & Family Trees ----------

@router.get("/civilizations")
async def get_civilizations(request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        tl = _active_tl(sess, request)
        civs = sess.query(CivilizationRow).filter_by(timeline_id=tl.id).all()
        dips = sess.query(DiplomacyRow).filter_by(timeline_id=tl.id).all()
        regs = sess.query(WorldRegionRow).filter_by(timeline_id=tl.id).all()
        discs = sess.query(DiscoveryRow).filter_by(timeline_id=tl.id).all()
        fams = sess.query(FamilyRow).filter_by(timeline_id=tl.id).all()
        frels = sess.query(FamilyRelationshipRow).filter_by(timeline_id=tl.id).all()
        legs = sess.query(LegacyRecordRow).filter_by(timeline_id=tl.id).all()
        cmap = {c.id: c.name for c in sess.query(CharacterRow).filter_by(timeline_id=tl.id).all()}
        civ_map = {c.id: c.name for c in civs}
        return {
            "civilizations": [{"id": c.id, "name": c.name, "governance": c.governance, "color": c.color, "motto": c.motto, "treasury": c.treasury, "culture_summary": c.culture_summary} for c in civs],
            "diplomacy": [{"a": civ_map.get(d.civ_a_id, d.civ_a_id), "b": civ_map.get(d.civ_b_id, d.civ_b_id), "stance": d.stance, "trust": d.trust, "trade_agreement": d.trade_agreement, "knowledge_exchange": d.knowledge_exchange, "summary": d.last_event_summary} for d in dips],
            "regions": [{"id": r.id, "name": r.name, "biome": r.biome, "climate": r.climate, "x": r.center_x, "z": r.center_z, "resources": r.natural_resources_json, "settlement_score": r.settlement_score} for r in regs],
            "discoveries": [{"id": d.id, "name": d.name, "category": d.category, "effect": d.effect_summary, "discoverer": cmap.get(d.discoverer_id, "Unknown"), "sim_time": d.discovered_sim_time} for d in discs],
            "families": [{"id": f.id, "surname": f.surname, "motto": f.motto} for f in fams],
            "family_links": [{"from": cmap.get(l.from_character_id, l.from_character_id), "to": cmap.get(l.to_character_id, l.to_character_id), "relation": l.relation_type} for l in frels],
            "legacies": [{"name": l.character_name, "profession": l.profession, "summary": l.summary, "achievements": l.achievements_json} for l in legs],
        }


@router.post("/regions/expand")
async def api_expand_region(request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        tl = _active_tl(sess, request)
        reg = expand_region(sess, tl.id, "observer", tl.sim_time_min, k._get_rng(tl))
        if not reg:
            return {"created": False, "message": "All valley regions around Echovale are already explored."}
        emit_event(sess, tl, event_type="REGION_DISCOVERED", category="civilization", title=f"Charted {reg.name}", details=f"Biome: {reg.biome}, Climate: {reg.climate}.", source_mode="observer", importance=8)
        return {"created": True, "region": {"id": reg.id, "name": reg.name, "biome": reg.biome, "climate": reg.climate}}


# ---------- History Archive & Causal Time Machine ----------

@router.get("/history")
async def get_history(request: Request, category: Optional[str] = None, limit: int = Query(default=100, le=300)):
    k = _kernel(request)
    with k.db.session() as sess:
        tl = _active_tl(sess, request)
        q = sess.query(WorldEventRow).filter_by(timeline_id=tl.id)
        if category and category != "all":
            q = q.filter_by(category=category)
        evs = q.order_by(WorldEventRow.seq.desc()).limit(limit).all()
        weather_hist = sess.query(WeatherHistoryRow).filter_by(timeline_id=tl.id).order_by(WeatherHistoryRow.id.desc()).limit(20).all()
        return {
            "events": [
                {
                    "id": e.id, "seq": e.seq, "day": e.day, "sim_time": e.sim_time_min, "event_type": e.event_type,
                    "category": e.category, "title": e.title, "details": e.details,
                    "participants": e.participants_json, "location_id": e.location_id,
                    "causation_event_id": e.causation_event_id, "source_mode": e.source_mode, "importance": e.importance,
                }
                for e in evs
            ],
            "weather_history": [{"season": w.season, "condition": w.condition, "temp_c": w.temperature_c, "wind_kph": w.wind_kph, "crop_modifier": w.crop_modifier} for w in weather_hist],
        }


@router.get("/causality")
async def get_causality(request: Request, timeline_id: Optional[str] = None):
    k = _kernel(request)
    with k.db.session() as sess:
        tid = timeline_id or k.active_timeline_id
        return causal_graph(sess, tid)


# ---------- Snapshots, Timelines, Parallel Universes & Butterfly Comparison ----------

@router.get("/universes")
async def list_universes(request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        worlds = sess.query(WorldRow).order_by(WorldRow.created_at.asc()).all()
        tls = sess.query(TimelineRow).order_by(TimelineRow.created_at.asc()).all()
        snaps = sess.query(WorldSnapshotRow).order_by(WorldSnapshotRow.created_at.desc()).limit(40).all()
        return {
            "active_world_id": k.active_world_id,
            "active_timeline_id": k.active_timeline_id,
            "worlds": [{"id": w.id, "name": w.name, "seed": w.seed, "description": w.description} for w in worlds],
            "timelines": [
                {
                    "id": t.id, "world_id": t.world_id, "name": t.name, "parent_timeline_id": t.parent_timeline_id,
                    "status": t.status, "day": int(t.sim_time_min // 1440) + 1, "season": t.season, "weather": t.weather,
                    "state_hash": t.state_hash[:12], "notes": t.notes,
                }
                for t in tls
            ],
            "snapshots": [
                {"id": s.id, "world_id": s.world_id, "timeline_id": s.timeline_id, "label": s.label, "day": int(s.sim_time_min // 1440) + 1, "state_hash": s.state_hash[:12]}
                for s in snaps
            ],
        }


class CreateUniverseReq(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    seed: int = 101


@router.post("/universes")
async def create_universe(payload: CreateUniverseReq, request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        w, tl = seed_fresh_universe(sess, world_name=payload.name, timeline_name="Prime Timeline", seed=payload.seed)
        create_snapshot(sess, tl.id, label="Founding Snapshot")
        return {"world_id": w.id, "timeline_id": tl.id, "name": w.name}


@router.post("/snapshots")
async def api_create_snapshot(request: Request, label: str = Query(default="Observer Snapshot")):
    k = _kernel(request)
    with k.db.session() as sess:
        tl = _active_tl(sess, request)
        snap = create_snapshot(sess, tl.id, label=label)
        return {"id": snap.id, "label": snap.label, "state_hash": snap.state_hash[:12]}


class BranchReq(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    snapshot_id: Optional[str] = None
    seed_override: Optional[int] = None
    notes: str = ""


@router.post("/timelines/branch")
async def api_branch_timeline(payload: BranchReq, request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        if payload.snapshot_id:
            snap = sess.get(WorldSnapshotRow, payload.snapshot_id)
            if not snap:
                raise HTTPException(404, "Snapshot not found")
        else:
            tl = _active_tl(sess, request)
            snap = create_snapshot(sess, tl.id, label=f"Fork base for {payload.name}")
        branch = branch_from_snapshot(sess, snap, new_name=payload.name, seed_override=payload.seed_override, notes=payload.notes)
        emit_event(sess, branch, event_type="TIMELINE_BRANCHED", category="system", title=f"Branched {branch.name}", details=f"Isolated from snapshot {snap.id}.", source_mode="observer", importance=8)
        return {"id": branch.id, "name": branch.name, "parent_timeline_id": branch.parent_timeline_id, "state_hash": branch.state_hash[:12]}


@router.post("/timelines/{timeline_id}/activate")
async def api_activate_timeline(timeline_id: str, request: Request):
    k = _kernel(request)
    try:
        return k.switch_timeline(timeline_id)
    except ValueError as e:
        raise HTTPException(404, str(e))


@router.get("/timelines/compare")
async def api_compare_timelines(a: str, b: str, request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        try:
            return compare_timelines(sess, a, b)
        except ValueError as e:
            raise HTTPException(404, str(e))


# ---------- God Mode / Observer Interventions ----------

class InterventionReq(BaseModel):
    action_type: Literal["set_weather", "give_resource", "inject_event", "spawn_tradition", "disclose_secret", "spawn_resident"]
    target_id: Optional[str] = None
    parameters: dict[str, Any] = Field(default_factory=dict)
    note: str = ""


@router.post("/godmode/intervene")
async def api_intervene(payload: InterventionReq, request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        tl = _active_tl(sess, request)
        p = payload.parameters
        summary = ""

        if payload.action_type == "set_weather":
            w = str(p.get("weather", "rain"))
            if w not in ("clear", "golden", "rain", "storm", "drought", "overcast"):
                raise HTTPException(400, "Invalid weather condition")
            tl.weather = w
            summary = f"Observer set weather to {w}."
        elif payload.action_type == "give_resource":
            rkey = str(p.get("resource_key", "food"))
            amt = float(p.get("amount", 15))
            adjust_world_resource(sess, tl.id, rkey, amt)
            summary = f"Observer adjusted {rkey} by {amt:+.1f}."
        elif payload.action_type == "spawn_tradition":
            name = str(p.get("name", "Harvest Lantern Night"))
            desc = str(p.get("description", "Shared feast around the singing fountain."))
            observe_tradition(sess, tl.id, name, desc, None, tl.sim_time_min)
            summary = f"Introduced tradition '{name}'."
        elif payload.action_type == "disclose_secret":
            sid = int(p.get("secret_id", 0))
            sec = sess.get(CharacterSecretRow, sid)
            if not sec:
                raise HTTPException(404, "Secret not found")
            sec.disclosed = True
            summary = f"Disclosed secret '{sec.title}' publicly."
        elif payload.action_type == "spawn_resident":
            name = str(p.get("name", f"Traveler {uuid.uuid4().hex[:3].upper()}"))
            prof = str(p.get("profession", "Gatherer"))
            cid = f"ch_{tl.id}_{uuid.uuid4().hex[:5]}"
            c = CharacterRow(
                id=cid, timeline_id=tl.id, char_key=uuid.uuid4().hex[:6], name=name, profession=prof,
                bio=f"Arrived in Echovale as a traveling {prof.lower()}.",
                home_location="residential", work_location="town_square", current_location="town_square",
                pos_x=0.5, pos_y=0.0, pos_z=5.0, age_days=8760, life_stage="adult", is_alive=True, currency=25.0,
                appearance_json={"skin": "#e6bc9c", "hair": "#3b261d", "primary_color": "#6b4f82", "secondary_color": "#2f2c38", "accent_color": "#f2ca52", "hat_style": "hood", "prop_style": "compass", "height_scale": 1.0, "has_beard": False},
                personal_values_json=["curiosity", "belonging"], motivations_json=["Find a place in Echovale"],
            )
            sess.add(c); sess.flush()
            sess.add(CharacterTraitRow(character_id=cid, curiosity=0.75, sociability=0.72, empathy=0.68, conscientiousness=0.62, independence=0.6, risk_tolerance=0.65, honesty=0.78, ambition=0.6))
            sess.add(CharacterNeedRow(character_id=cid))
            sess.add(CharacterEmotionRow(character_id=cid))
            summary = f"Spawned new resident {name} ({prof})."
        else:
            ev_title = str(p.get("title", "Unexpected Valley Event"))
            ev_desc = str(p.get("description", "Observer triggered a notable moment across Echovale."))
            emit_event(sess, tl, event_type="WORLD_EVENT_TRIGGERED", category="world_event", title=ev_title, details=ev_desc, source_mode="observer", importance=9)
            summary = ev_title

        sess.add(InterventionLogRow(timeline_id=tl.id, action_type=payload.action_type, target_id=payload.target_id, parameters_json=p, sim_time_min=tl.sim_time_min, note=payload.note or summary))
        emit_event(sess, tl, event_type="OBSERVER_INTERVENTION", category="world_event", title=f"Intervention: {payload.action_type.replace('_', ' ')}", details=summary, source_mode="observer", importance=8)
        return {"ok": True, "summary": summary, "world": k.serialize_snapshot(sess, tl.id)}


@router.get("/godmode/logs")
async def get_intervention_logs(request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        tl = _active_tl(sess, request)
        logs = sess.query(InterventionLogRow).filter_by(timeline_id=tl.id).order_by(InterventionLogRow.id.desc()).limit(40).all()
        secrets = sess.query(CharacterSecretRow).filter_by(timeline_id=tl.id).all()
        chars = {c.id: c.name for c in sess.query(CharacterRow).filter_by(timeline_id=tl.id).all()}
        return {
            "logs": [{"id": l.id, "action": l.action_type, "note": l.note, "sim_time": l.sim_time_min} for l in logs],
            "secrets": [{"id": s.id, "owner": chars.get(s.owner_character_id, s.owner_character_id), "title": s.title, "content": s.content, "disclosed": s.disclosed} for s in secrets],
        }


# ---------- Experiments ----------

@router.get("/experiments")
async def list_experiments(request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        exps = sess.query(ExperimentRow).order_by(ExperimentRow.created_at.desc()).all()
        out = []
        for e in exps:
            runs = sess.query(ExperimentRunRow).filter_by(experiment_id=e.id).all()
            r_out = []
            for r in runs:
                ms = {m.metric_key: m.metric_value for m in sess.query(ExperimentMetricRow).filter_by(run_id=r.id).all()}
                r_out.append({"id": r.id, "timeline_id": r.timeline_id, "run_index": r.run_index, "seed": r.seed, "status": r.status, "metrics": ms})
            out.append({"id": e.id, "name": e.name, "hypothesis": e.hypothesis, "status": e.status, "duration_sim_minutes": e.duration_sim_minutes, "num_runs": e.num_runs, "config": e.config_json, "runs": r_out})
        return {"experiments": out}


class CreateExpReq(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    hypothesis: str = ""
    duration_sim_minutes: int = Field(default=360, ge=60, le=2880)
    num_runs: int = Field(default=2, ge=1, le=4)
    weather_override: Optional[str] = None
    food_delta: Optional[float] = None


@router.post("/experiments")
async def api_create_experiment(payload: CreateExpReq, request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        tl = _active_tl(sess, request)
        snap = create_snapshot(sess, tl.id, label=f"Experiment base: {payload.name}")
        cfg: dict[str, Any] = {}
        if payload.weather_override:
            cfg["weather"] = payload.weather_override
        if payload.food_delta is not None:
            cfg["food_delta"] = payload.food_delta
        exp = ExperimentRow(
            id=f"exp_{uuid.uuid4().hex[:8]}", name=payload.name, hypothesis=payload.hypothesis,
            base_world_id=tl.world_id, base_snapshot_id=snap.id,
            duration_sim_minutes=payload.duration_sim_minutes, num_runs=payload.num_runs, config_json=cfg,
        )
        sess.add(exp)
        sess.flush()
        return {"id": exp.id, "name": exp.name, "status": exp.status}


@router.post("/experiments/{exp_id}/run")
async def api_run_experiment(exp_id: str, request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        try:
            return k.run_experiment(sess, exp_id)
        except ValueError as e:
            raise HTTPException(404, str(e))


# ---------- AI Research Lab (Read-Only) ----------

@router.get("/research")
async def list_research(request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        tl = _active_tl(sess, request)
        reps = sess.query(ResearchReportRow).filter_by(timeline_id=tl.id).order_by(ResearchReportRow.created_at.desc()).all()
        hyps = sess.query(ResearchHypothesisRow).filter_by(timeline_id=tl.id).order_by(ResearchHypothesisRow.created_at.desc()).all()
        return {
            "reports": [
                {"id": r.id, "category": r.category, "title": r.title, "summary": r.summary, "findings": r.findings_json, "recommendations": r.recommendations_json, "sim_time": r.created_sim_time}
                for r in reps
            ],
            "hypotheses": [
                {"id": h.id, "statement": h.statement, "status": h.status, "confidence": h.confidence}
                for h in hyps
            ],
        }


@router.post("/research/generate")
async def api_generate_research(request: Request, category: str = Query(default="overview")):
    k = _kernel(request)
    with k.db.session() as sess:
        tl = _active_tl(sess, request)
        rep = generate_research_report(sess, tl.id, category=category)
        return {"id": rep.id, "title": rep.title, "summary": rep.summary, "findings": rep.findings_json, "recommendations": rep.recommendations_json}


# ---------- AI Settings (Multi-Model Profiles & Logs) ----------

@router.get("/ai/profiles")
async def list_ai_profiles(request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        profs = sess.query(AIProviderProfileRow).all()
        logs = sess.query(AIRequestLogRow).order_by(AIRequestLogRow.id.desc()).limit(30).all()
        return {
            "profiles": [serialize_profile(p) for p in profs],
            "logs": [
                {"id": l.id, "task": l.task_kind, "model": l.model_name, "status": l.status, "latency_ms": l.latency_ms, "tokens_in": l.prompt_tokens, "tokens_out": l.completion_tokens, "error": l.error_message}
                for l in logs
            ],
        }


class ProfilePatchReq(BaseModel):
    api_base_url: Optional[str] = None
    api_key: Optional[str] = None
    model_name: Optional[str] = None
    temperature: Optional[float] = Field(default=None, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(default=None, ge=64, le=4096)
    max_concurrency: Optional[int] = Field(default=None, ge=1, le=8)
    decision_cooldown_s: Optional[float] = Field(default=None, ge=4.0, le=180.0)
    enabled: Optional[bool] = None


@router.put("/ai/profiles/{profile_id}")
async def update_ai_profile(profile_id: str, payload: ProfilePatchReq, request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        p = sess.get(AIProviderProfileRow, profile_id)
        if not p:
            raise HTTPException(404, "Profile not found")
        data = payload.model_dump(exclude_unset=True)
        for field_name, val in data.items():
            if field_name == "api_key":
                if val is not None and val.strip():
                    p.api_key = val.strip()
            elif val is not None:
                setattr(p, field_name, val)
        sess.flush()
        return serialize_profile(p)


@router.post("/ai/profiles/{profile_id}/test")
async def api_test_profile(profile_id: str, request: Request):
    k = _kernel(request)
    with k.db.session() as sess:
        p = sess.get(AIProviderProfileRow, profile_id)
        if not p:
            raise HTTPException(404, "Profile not found")
        return await test_profile_connection(p)
