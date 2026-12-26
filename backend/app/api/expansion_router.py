"""REST API router for Features 26-45 (Perception, Planning, Governance, Diplomacy, Ecology, Logistics, Migration, Workshop, Observatory, Resilience, Emotions, Conflict, Factions, War, Justice, Reputation, Reconciliation & Story Director)."""
from __future__ import annotations

import uuid
from typing import Any, Optional
from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel, Field

from app.conflict.emotions import EMOTIONS_LIST, ensure_emotions_20, serialize_emotions_20, trigger_emotion
from app.conflict.engine import (
    CONFLICT_PRESETS, challenge_faction_leadership, declare_war, end_war_with_peace,
    ensure_conflict_foundations, get_conflict_config, initiate_or_escalate_conflict,
    resolve_battle, set_conflict_preset,
)
from app.database.expansion_models import (
    AgreementRow, BattleRecordRow, CharacterBeliefRow, CharacterCombatStatsRow,
    CharacterInjuryRow, CharacterPlanRow, CombatEncounterRow, CrimeRecordRow,
    CrisisRow, DecisionRecordRow, DiplomaticTreatyRow, EcologyStateRow,
    EmotionalHistoryRow, EmotionalTriggerRow, FactionMemberRow, FactionRelationshipRow,
    FactionRow, GovernanceProfileRow, GovernanceProposalRow, InfrastructureNodeRow,
    InvestigationRow, JusticeCaseRow, LawRow, LogisticsShipmentRow, MemorialRow,
    MigrationRecordRow, MilitaryOrganizationRow, MilitaryUnitRow, NegotiationRecordRow,
    PerceptionObservationRow, PersonalConflictRow, PlanStepRow, ReconciliationEventRow,
    ReputationRecordRow, ResilienceSnapshotRow, StoryDirectorEventRow, SupplyRouteRow,
    WarRecordRow, WildlifePopulationRow, WorldTemplateRow,
)
from app.database.models import CharacterRow, CivilizationRow, WorldRegionRow
from app.diplomacy.service import break_agreement, create_agreement, sign_treaty
from app.ecology.service import ensure_ecology, step_ecology
from app.governance.service import create_proposal, ensure_governance, vote_and_resolve_proposal
from app.justice.service import attempt_reconciliation, ensure_reputation, record_crime_and_investigate, resolve_justice_case
from app.logistics.service import dispatch_shipment, ensure_infrastructure, repair_infrastructure
from app.migration.service import migrate_character
from app.perception.service import character_beliefs_for, record_observation
from app.planning.service import advance_plan_step, create_plan
from app.resilience.service import evaluate_resilience, trigger_emergency_response
from app.simulation.events import emit_event
from app.story_director.service import evaluate_story_opportunities
from app.world_workshop.service import ensure_default_templates, generate_world_from_template

exp_router = APIRouter(prefix="/api/ext", tags=["expansion"])


def _k(request: Request):
    return request.app.state.kernel


def _ensure_all(sess, tl_id: str) -> None:
    ensure_governance(sess, tl_id)
    ensure_ecology(sess, tl_id)
    ensure_infrastructure(sess, tl_id)
    ensure_emotions_20(sess, tl_id)
    ensure_conflict_foundations(sess, tl_id)
    ensure_reputation(sess, tl_id)
    ensure_default_templates(sess)


# ---------- Feature 26: Perception & Beliefs ----------

@exp_router.get("/perception")
async def get_perception(request: Request, character_id: Optional[str] = None):
    k = _k(request)
    with k.db.session() as sess:
        tl_id = k.active_timeline_id
        chars = {c.id: c.name for c in sess.query(CharacterRow).filter_by(timeline_id=tl_id).all()}
        obs_q = sess.query(PerceptionObservationRow).filter_by(timeline_id=tl_id)
        blf_q = sess.query(CharacterBeliefRow).filter_by(timeline_id=tl_id)
        if character_id:
            obs_q = obs_q.filter_by(observer_id=character_id)
            blf_q = blf_q.filter_by(character_id=character_id)
        obs = obs_q.order_by(PerceptionObservationRow.sim_time_min.desc()).limit(40).all()
        blfs = blf_q.order_by(CharacterBeliefRow.updated_sim_time.desc()).limit(50).all()
        return {
            "observations": [
                {"id": o.id, "observer": chars.get(o.observer_id, o.observer_id), "mode": o.mode, "raw_fact": o.raw_fact, "interpretation": o.interpretation, "reliability": o.reliability, "misunderstood": o.misunderstood}
                for o in obs
            ],
            "beliefs": [
                {"id": b.id, "character": chars.get(b.character_id, b.character_id), "character_id": b.character_id, "topic_key": b.topic_key, "statement": b.statement, "status": b.epistemic_status, "confidence": b.confidence, "contradicts": b.contradicts_belief_id, "revisions": b.revision_count}
                for b in blfs
            ],
        }


# ---------- Feature 27: Long-Term Planning ----------

@exp_router.get("/plans")
async def list_plans(request: Request):
    k = _k(request)
    with k.db.session() as sess:
        tl_id = k.active_timeline_id
        chars = {c.id: c.name for c in sess.query(CharacterRow).filter_by(timeline_id=tl_id).all()}
        plans = sess.query(CharacterPlanRow).filter_by(timeline_id=tl_id).order_by(CharacterPlanRow.created_sim_time.desc()).all()
        out = []
        for p in plans:
            steps = sess.query(PlanStepRow).filter_by(plan_id=p.id).order_by(PlanStepRow.step_order.asc()).all()
            out.append({
                "id": p.id, "character": chars.get(p.character_id, p.character_id), "goal_type": p.goal_type,
                "title": p.title, "status": p.status, "progress_pct": p.progress_pct,
                "reserved": p.reserved_resources_json, "fallback": p.fallback_strategy, "notes": p.revision_notes,
                "steps": [{"key": s.step_key, "description": s.description, "status": s.status, "resource": s.required_resource, "qty": s.required_qty} for s in steps],
            })
        return {"plans": out}


class CreatePlanReq(BaseModel):
    character_id: str
    goal_type: str = "establish_business"
    title: Optional[str] = None


@exp_router.post("/plans")
async def api_create_plan(payload: CreatePlanReq, request: Request):
    k = _k(request)
    with k.db.session() as sess:
        tl = sess.get(CharacterRow, payload.character_id)
        if not tl:
            raise HTTPException(404, "Character not found")
        from app.database.models import TimelineRow
        trow = sess.get(TimelineRow, k.active_timeline_id)
        plan = create_plan(sess, trow.id, tl, payload.goal_type, payload.title, trow.sim_time_min)
        return {"id": plan.id, "title": plan.title, "status": plan.status}


@exp_router.post("/plans/{plan_id}/advance")
async def api_advance_plan(plan_id: str, request: Request):
    k = _k(request)
    with k.db.session() as sess:
        plan = sess.get(CharacterPlanRow, plan_id)
        if not plan:
            raise HTTPException(404, "Plan not found")
        from app.database.models import TimelineRow
        trow = sess.get(TimelineRow, k.active_timeline_id)
        return advance_plan_step(sess, plan, trow.sim_time_min)


# ---------- Feature 28: Governance & Laws ----------

@exp_router.get("/governance")
async def get_governance(request: Request):
    k = _k(request)
    with k.db.session() as sess:
        tl_id = k.active_timeline_id
        _ensure_all(sess, tl_id)
        civs = {c.id: c.name for c in sess.query(CivilizationRow).filter_by(timeline_id=tl_id).all()}
        chars = {c.id: c.name for c in sess.query(CharacterRow).filter_by(timeline_id=tl_id).all()}
        profs = sess.query(GovernanceProfileRow).filter_by(timeline_id=tl_id).all()
        props = sess.query(GovernanceProposalRow).filter_by(timeline_id=tl_id).order_by(GovernanceProposalRow.created_sim_time.desc()).all()
        laws = sess.query(LawRow).filter_by(timeline_id=tl_id).all()
        return {
            "profiles": [{"civ_id": p.civilization_id, "civ": civs.get(p.civilization_id, ""), "system_type": p.system_type, "leader": chars.get(p.leader_character_id or "", "Council"), "approval": p.public_approval, "stability": p.stability} for p in profs],
            "proposals": [{"id": p.id, "civ": civs.get(p.civilization_id, ""), "type": p.proposal_type, "title": p.title, "description": p.description, "for": p.votes_for, "against": p.votes_against, "status": p.status} for p in props],
            "laws": [{"id": l.id, "title": l.title, "description": l.description, "compliance": l.compliance_rate, "active": l.active} for l in laws],
        }


class ProposalReq(BaseModel):
    title: str
    description: str = ""
    proposal_type: str = "law"


@exp_router.post("/governance/proposals")
async def api_new_proposal(payload: ProposalReq, request: Request):
    k = _k(request)
    with k.db.session() as sess:
        tl_id = k.active_timeline_id
        _ensure_all(sess, tl_id)
        civ = sess.query(CivilizationRow).filter_by(timeline_id=tl_id, civ_key="echovale").first()
        from app.database.models import TimelineRow
        trow = sess.get(TimelineRow, tl_id)
        p = create_proposal(sess, tl_id, civ.id, None, payload.title, payload.description, payload.proposal_type, trow.sim_time_min)
        return {"id": p.id, "title": p.title, "status": p.status}


@exp_router.post("/governance/proposals/{proposal_id}/vote")
async def api_vote_proposal(proposal_id: str, request: Request):
    k = _k(request)
    with k.db.session() as sess:
        from app.database.models import TimelineRow
        trow = sess.get(TimelineRow, k.active_timeline_id)
        p = vote_and_resolve_proposal(sess, proposal_id, trow.sim_time_min)
        return {"id": p.id, "status": p.status, "votes_for": p.votes_for, "votes_against": p.votes_against}


# ---------- Features 29 & 40: Diplomacy & Negotiations ----------

@exp_router.get("/diplomacy")
async def get_diplomacy(request: Request):
    k = _k(request)
    with k.db.session() as sess:
        tl_id = k.active_timeline_id
        ags = sess.query(AgreementRow).filter_by(timeline_id=tl_id).order_by(AgreementRow.created_sim_time.desc()).all()
        negs = sess.query(NegotiationRecordRow).filter_by(timeline_id=tl_id).order_by(NegotiationRecordRow.id.desc()).limit(25).all()
        treaties = sess.query(DiplomaticTreatyRow).filter_by(timeline_id=tl_id).order_by(DiplomaticTreatyRow.signed_sim_time.desc()).all()
        return {
            "agreements": [{"id": a.id, "type": a.agreement_type, "title": a.title, "party_a": a.party_a_id, "party_b": a.party_b_id, "status": a.status, "terms": a.terms_json} for a in ags],
            "negotiations": [{"id": n.id, "summary": n.summary, "outcome": n.outcome} for n in negs],
            "treaties": [{"id": t.id, "type": t.treaty_type, "status": t.status, "terms": t.terms_json} for t in treaties],
        }


class AgreementReq(BaseModel):
    agreement_type: str = "trade"
    party_a_id: str
    party_b_id: str
    title: str
    terms: dict[str, Any] = Field(default_factory=dict)


@exp_router.post("/agreements")
async def api_create_agreement(payload: AgreementReq, request: Request):
    k = _k(request)
    with k.db.session() as sess:
        from app.database.models import TimelineRow
        trow = sess.get(TimelineRow, k.active_timeline_id)
        ag = create_agreement(sess, trow.id, agreement_type=payload.agreement_type, party_a_type="character", party_a_id=payload.party_a_id, party_b_type="character", party_b_id=payload.party_b_id, title=payload.title, terms=payload.terms, sim_time_min=trow.sim_time_min)
        return {"id": ag.id, "status": ag.status}


@exp_router.post("/treaties/{treaty_type}")
async def api_sign_treaty(treaty_type: str, request: Request):
    k = _k(request)
    with k.db.session() as sess:
        from app.database.models import TimelineRow
        trow = sess.get(TimelineRow, k.active_timeline_id)
        civs = sess.query(CivilizationRow).filter_by(timeline_id=trow.id).all()
        if len(civs) < 2:
            raise HTTPException(400, "Need at least two civilizations")
        tr = sign_treaty(sess, trow.id, civs[0].id, civs[1].id, treaty_type, {"scope": "valley_border"}, trow.sim_time_min)
        return {"id": tr.id, "type": tr.treaty_type, "status": tr.status}


# ---------- Feature 30: Ecology & Wildlife ----------

@exp_router.get("/ecology")
async def get_ecology(request: Request):
    k = _k(request)
    with k.db.session() as sess:
        tl_id = k.active_timeline_id
        _ensure_all(sess, tl_id)
        regs = {r.id: r.name for r in sess.query(WorldRegionRow).filter_by(timeline_id=tl_id).all()}
        states = sess.query(EcologyStateRow).filter_by(timeline_id=tl_id).all()
        pops = sess.query(WildlifePopulationRow).filter_by(timeline_id=tl_id).all()
        return {
            "regions": [
                {"region": regs.get(s.region_id, s.region_id), "forest_cover": s.forest_cover_pct, "soil_fertility": s.soil_fertility_pct, "biomass": s.plant_biomass, "water_quality": s.water_quality_pct, "balance": s.balance_index, "stress": s.depletion_stress}
                for s in states
            ],
            "wildlife": [
                {"region": regs.get(p.region_id, p.region_id), "species": p.species, "role": p.role, "population": p.population, "capacity": p.carrying_capacity, "habitat_health": p.habitat_health}
                for p in pops
            ],
        }


# ---------- Feature 31: Infrastructure & Logistics ----------

@exp_router.get("/infrastructure")
async def get_infrastructure(request: Request):
    k = _k(request)
    with k.db.session() as sess:
        tl_id = k.active_timeline_id
        _ensure_all(sess, tl_id)
        nodes = sess.query(InfrastructureNodeRow).filter_by(timeline_id=tl_id).all()
        routes = sess.query(SupplyRouteRow).filter_by(timeline_id=tl_id).all()
        ships = sess.query(LogisticsShipmentRow).filter_by(timeline_id=tl_id).order_by(LogisticsShipmentRow.sim_time_min.desc()).limit(20).all()
        return {
            "nodes": [{"id": n.id, "type": n.node_type, "name": n.name, "location": n.location_id, "condition": n.condition_pct, "capacity": n.capacity, "status": n.status} for n in nodes],
            "routes": [{"id": r.id, "name": r.name, "from": r.from_location, "to": r.to_location, "quality": r.road_quality, "travel_cost": r.travel_cost, "bottleneck": r.bottleneck_score} for r in routes],
            "shipments": [{"id": s.id, "resource": s.resource_key, "qty": s.quantity, "status": s.status} for s in ships],
        }


@exp_router.post("/infrastructure/{node_id}/repair")
async def api_repair_infra(node_id: str, request: Request):
    k = _k(request)
    with k.db.session() as sess:
        n = repair_infrastructure(sess, node_id)
        return {"id": n.id, "condition": n.condition_pct, "status": n.status}


# ---------- Feature 32: Migration ----------

@exp_router.get("/migrations")
async def get_migrations(request: Request):
    k = _k(request)
    with k.db.session() as sess:
        recs = sess.query(MigrationRecordRow).filter_by(timeline_id=k.active_timeline_id).order_by(MigrationRecordRow.id.desc()).all()
        return {"migrations": [{"character": r.character_name, "reason": r.reason, "motivation": r.motivation_type, "knowledge": r.knowledge_transferred, "integration": r.integration_pct} for r in recs]}


@exp_router.post("/migrations/{character_id}")
async def api_migrate(character_id: str, request: Request, reason: str = Query(default="Seeking new trade opportunity")):
    k = _k(request)
    with k.db.session() as sess:
        from app.database.models import TimelineRow
        trow = sess.get(TimelineRow, k.active_timeline_id)
        ch = sess.get(CharacterRow, character_id)
        if not ch:
            raise HTTPException(404, "Character not found")
        target = sess.query(CivilizationRow).filter(CivilizationRow.timeline_id == trow.id, CivilizationRow.id != ch.civilization_id).first()
        if not target:
            raise HTTPException(400, "No other civilization available")
        rec = migrate_character(sess, timeline_id=trow.id, character=ch, target_civ=target, reason=reason, sim_time_min=trow.sim_time_min)
        emit_event(sess, trow, event_type="RESIDENT_MIGRATED", category="civilization", title=f"{ch.name} relocated to {target.name}", details=reason, source_entity_id=ch.id, importance=8)
        return {"character": rec.character_name, "to_civ": target.name}


# ---------- Feature 33: Echo World Workshop ----------

@exp_router.get("/workshop/templates")
async def list_templates(request: Request):
    k = _k(request)
    with k.db.session() as sess:
        ensure_default_templates(sess)
        rows = sess.query(WorldTemplateRow).order_by(WorldTemplateRow.updated_at.desc()).all()
        return {"templates": [{"id": t.id, "name": t.name, "version": t.version, "description": t.description, "config": t.config_json} for t in rows]}


class TemplateReq(BaseModel):
    name: str
    version: str = "1.0.0"
    description: str = ""
    config: dict[str, Any] = Field(default_factory=dict)


@exp_router.post("/workshop/templates")
async def save_template(payload: TemplateReq, request: Request):
    k = _k(request)
    with k.db.session() as sess:
        t = WorldTemplateRow(id=f"tpl_{uuid.uuid4().hex[:8]}", name=payload.name, version=payload.version, description=payload.description, config_json=payload.config)
        sess.add(t)
        sess.flush()
        return {"id": t.id, "name": t.name}


@exp_router.post("/workshop/templates/{tpl_id}/generate")
async def generate_from_template(tpl_id: str, request: Request, world_name: str = Query(default="Custom Echovale")):
    k = _k(request)
    with k.db.session() as sess:
        tpl = sess.get(WorldTemplateRow, tpl_id)
        if not tpl:
            raise HTTPException(404, "Template not found")
        return generate_world_from_template(sess, tpl, world_name, seed=108)


# ---------- Feature 34: Decision Observatory ----------

@exp_router.get("/decisions")
async def get_decisions(request: Request, character_id: Optional[str] = None):
    k = _k(request)
    with k.db.session() as sess:
        tl_id = k.active_timeline_id
        chars = {c.id: c.name for c in sess.query(CharacterRow).filter_by(timeline_id=tl_id).all()}
        q = sess.query(DecisionRecordRow).filter_by(timeline_id=tl_id)
        if character_id:
            q = q.filter_by(character_id=character_id)
        rows = q.order_by(DecisionRecordRow.sim_time_min.desc()).limit(40).all()
        return {
            "decisions": [
                {
                    "id": d.id, "character": chars.get(d.character_id, d.character_id),
                    "selected_action": d.selected_action, "rationale_summary": d.rationale_summary,
                    "available_actions": d.available_actions_json, "observations": d.observations_json,
                    "memories": d.memories_json, "goals": d.active_goals_json,
                    "validation_passed": d.validation_passed, "outcome": d.outcome_summary, "source": d.source_mode,
                }
                for d in rows
            ]
        }


# ---------- Feature 35: Resilience & Crises ----------

@exp_router.get("/resilience")
async def get_resilience(request: Request):
    k = _k(request)
    with k.db.session() as sess:
        tl_id = k.active_timeline_id
        _ensure_all(sess, tl_id)
        from app.database.models import TimelineRow
        trow = sess.get(TimelineRow, tl_id)
        latest = evaluate_resilience(sess, tl_id, trow.sim_time_min)
        crises = sess.query(CrisisRow).filter_by(timeline_id=tl_id).order_by(CrisisRow.started_sim_time.desc()).all()
        return {
            "latest": {"overall": latest.overall_score, "food_buffer": latest.food_buffer_score, "infra": latest.infra_score, "social": latest.social_cohesion_score, "ecology": latest.ecology_score},
            "crises": [{"id": c.id, "type": c.crisis_type, "title": c.title, "severity": c.severity, "status": c.status, "plan": c.emergency_plan} for c in crises],
        }


@exp_router.post("/resilience/crises/{crisis_id}/respond")
async def api_respond_crisis(crisis_id: str, request: Request):
    k = _k(request)
    with k.db.session() as sess:
        from app.database.models import TimelineRow
        trow = sess.get(TimelineRow, k.active_timeline_id)
        c = trigger_emergency_response(sess, crisis_id, trow.sim_time_min)
        return {"id": c.id, "status": c.status}


# ---------- Features 36-41: Emotions (20), Conflict, Factions, War & Memorials ----------

@exp_router.get("/conflict/overview")
async def get_conflict_overview(request: Request):
    k = _k(request)
    with k.db.session() as sess:
        tl_id = k.active_timeline_id
        _ensure_all(sess, tl_id)
        chars = {c.id: c.name for c in sess.query(CharacterRow).filter_by(timeline_id=tl_id).all()}
        civs = {c.id: c.name for c in sess.query(CivilizationRow).filter_by(timeline_id=tl_id).all()}
        emotions = [
            {"id": c.id, "name": c.name, "emotions": serialize_emotions_20(sess.get(EmotionalHistoryRow, c.id))}
            for c in sess.query(CharacterRow).filter_by(timeline_id=tl_id).all()
        ]
        triggers = sess.query(EmotionalTriggerRow).filter_by(timeline_id=tl_id).order_by(EmotionalTriggerRow.id.desc()).limit(25).all()
        conflicts = sess.query(PersonalConflictRow).filter_by(timeline_id=tl_id).order_by(PersonalConflictRow.updated_sim_time.desc()).all()
        encounters = sess.query(CombatEncounterRow).filter_by(timeline_id=tl_id).order_by(CombatEncounterRow.sim_time_min.desc()).limit(15).all()
        injuries = sess.query(CharacterInjuryRow).filter_by(timeline_id=tl_id, healed=False).all()
        facs = sess.query(FactionRow).filter_by(timeline_id=tl_id).all()
        orgs = sess.query(MilitaryOrganizationRow).filter_by(timeline_id=tl_id).all()
        wars = sess.query(WarRecordRow).filter_by(timeline_id=tl_id).order_by(WarRecordRow.started_sim_time.desc()).all()
        battles = sess.query(BattleRecordRow).filter_by(timeline_id=tl_id).order_by(BattleRecordRow.sim_time_min.desc()).limit(20).all()
        mems = sess.query(MemorialRow).filter_by(timeline_id=tl_id).all()
        return {
            "preset": get_conflict_config(sess, tl_id),
            "emotions": emotions,
            "triggers": [{"character": chars.get(t.character_id, t.character_id), "emotion": t.emotion, "delta": t.delta, "cause": t.cause} for t in triggers],
            "conflicts": [{"id": c.id, "initiator": chars.get(c.initiator_id, c.initiator_id), "target": chars.get(c.target_id, c.target_id), "cause": c.cause, "stage": c.stage, "severity": c.severity, "outcome": c.outcome} for c in conflicts],
            "encounters": [{"id": e.id, "summary": e.summary, "resolution": e.resolution} for e in encounters],
            "injuries": [{"character": chars.get(i.character_id, i.character_id), "type": i.injury_type, "hours_left": i.recovery_remaining_hours, "cause": i.cause} for i in injuries],
            "factions": [
                {"id": f.id, "name": f.name, "ideology": f.ideology, "leader": chars.get(f.leader_id or "", "Vacant"), "influence": f.influence, "grievance": f.grievance, "members": sess.query(FactionMemberRow).filter_by(faction_id=f.id).count()}
                for f in facs
            ],
            "military": [
                {"name": o.name, "civ": civs.get(o.civilization_id, ""), "readiness": o.readiness, "morale": o.morale, "supply": o.supply_level, "units": [{"role": u.unit_role, "headcount": u.headcount, "strength": u.strength} for u in sess.query(MilitaryUnitRow).filter_by(org_id=o.id).all()]}
                for o in orgs
            ],
            "wars": [{"id": w.id, "aggressor": civs.get(w.aggressor_civ_id, ""), "defender": civs.get(w.defender_civ_id, ""), "cause": w.cause, "status": w.status, "agg_exhaust": w.aggressor_exhaustion, "def_exhaust": w.defender_exhaustion} for w in wars],
            "battles": [{"id": b.id, "region": b.region_name, "weather": b.weather, "summary": b.summary} for b in battles],
            "memorials": [{"title": m.title, "description": m.description} for m in mems],
        }


@exp_router.post("/conflict/preset/{preset}")
async def api_set_preset(preset: str, request: Request):
    k = _k(request)
    with k.db.session() as sess:
        try:
            return set_conflict_preset(sess, k.active_timeline_id, preset)
        except ValueError as e:
            raise HTTPException(400, str(e))


class EscalateConflictReq(BaseModel):
    initiator_id: str
    target_id: str
    cause: str = "Business pricing dispute"


@exp_router.post("/conflict/escalate")
async def api_escalate(payload: EscalateConflictReq, request: Request):
    k = _k(request)
    with k.db.session() as sess:
        from app.database.models import TimelineRow
        trow = sess.get(TimelineRow, k.active_timeline_id)
        a = sess.get(CharacterRow, payload.initiator_id)
        b = sess.get(CharacterRow, payload.target_id)
        if not a or not b:
            raise HTTPException(404, "Residents not found")
        cnf = initiate_or_escalate_conflict(sess, trow.id, a, b, payload.cause, trow.sim_time_min, k._get_rng(trow))
        emit_event(sess, trow, event_type="PERSONAL_CONFLICT", category="world_event", title=f"{a.name} vs {b.name} ({cnf.stage})", details=payload.cause, participants=[a.id, b.id], importance=8)
        return {"id": cnf.id, "stage": cnf.stage, "outcome": cnf.outcome}


@exp_router.post("/wars/declare")
async def api_declare_war(request: Request, cause: str = Query(default="Border trade tariff breakdown")):
    k = _k(request)
    with k.db.session() as sess:
        from app.database.models import TimelineRow
        trow = sess.get(TimelineRow, k.active_timeline_id)
        civs = sess.query(CivilizationRow).filter_by(timeline_id=trow.id).all()
        if len(civs) < 2:
            raise HTTPException(400, "Need 2 civilizations")
        w = declare_war(sess, trow.id, civs[0].id, civs[1].id, cause, trow.sim_time_min)
        btl = resolve_battle(sess, w, trow.weather, trow.sim_time_min, k._get_rng(trow))
        emit_event(sess, trow, event_type="WAR_DECLARED", category="world_event", title=f"War: {civs[0].name} vs {civs[1].name}", details=cause, importance=10)
        return {"war_id": w.id, "status": w.status, "first_battle": btl.summary}


@exp_router.post("/wars/{war_id}/peace")
async def api_peace(war_id: str, request: Request):
    k = _k(request)
    with k.db.session() as sess:
        from app.database.models import TimelineRow
        trow = sess.get(TimelineRow, k.active_timeline_id)
        w = end_war_with_peace(sess, war_id, trow.sim_time_min)
        return {"war_id": w.id, "status": w.status}


# ---------- Features 42-45: Justice, Reputation, Reconciliation & Story Director ----------

@exp_router.get("/justice")
async def get_justice(request: Request):
    k = _k(request)
    with k.db.session() as sess:
        tl_id = k.active_timeline_id
        _ensure_all(sess, tl_id)
        chars = {c.id: c.name for c in sess.query(CharacterRow).filter_by(timeline_id=tl_id).all()}
        crimes = sess.query(CrimeRecordRow).filter_by(timeline_id=tl_id).order_by(CrimeRecordRow.sim_time_min.desc()).all()
        cases = sess.query(JusticeCaseRow).filter_by(timeline_id=tl_id).all()
        reps = sess.query(ReputationRecordRow).filter_by(timeline_id=tl_id).all()
        recs = sess.query(ReconciliationEventRow).filter_by(timeline_id=tl_id).order_by(ReconciliationEventRow.id.desc()).limit(20).all()
        return {
            "crimes": [{"id": c.id, "type": c.offense_type, "summary": c.summary, "evidence": c.evidence_json} for c in crimes],
            "cases": [{"id": j.id, "accused": chars.get(j.accused_id, "Unknown"), "verdict": j.verdict, "penalty": j.penalty} for j in cases],
            "reputations": [{"character": chars.get(r.subject_id, r.subject_id), "community": r.community_id, "trustworthiness": r.trustworthiness, "popularity": r.popularity, "leadership": r.leadership_rep, "controversies": r.controversies_json} for r in reps],
            "reconciliations": [{"actor": chars.get(r.actor_id, r.actor_id), "target": chars.get(r.target_id, r.target_id), "kind": r.action_kind, "outcome": r.outcome, "summary": r.summary} for r in recs],
        }


@exp_router.get("/story-director")
async def get_story_director(request: Request):
    k = _k(request)
    with k.db.session() as sess:
        from app.database.models import TimelineRow
        trow = sess.get(TimelineRow, k.active_timeline_id)
        evaluate_story_opportunities(sess, trow.id, trow.sim_time_min)
        rows = sess.query(StoryDirectorEventRow).filter_by(timeline_id=trow.id).order_by(StoryDirectorEventRow.created_sim_time.desc()).limit(20).all()
        return {"events": [{"id": s.id, "pattern": s.trigger_pattern, "title": s.title, "rationale": s.rationale, "status": s.status, "action": s.proposed_action_json} for s in rows]}
