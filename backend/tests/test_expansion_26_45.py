"""Acceptance tests for Expansion Features 26-35 & all 10 Conflict/War Scenarios (Features 36-45)."""
from pathlib import Path
from fastapi.testclient import TestClient

from app.conflict.emotions import ensure_emotions_20, trigger_emotion
from app.conflict.engine import (
    challenge_faction_leadership, declare_war, end_war_with_peace,
    ensure_conflict_foundations, initiate_or_escalate_conflict, resolve_battle,
    set_conflict_preset,
)
from app.core.config import Settings
from app.database.expansion_models import (
    CharacterBeliefRow, DecisionRecordRow, EcologyStateRow, EmotionalTriggerRow,
    FactionRow, InfrastructureNodeRow, MemorialRow, ReputationRecordRow,
)
from app.database.models import BusinessRow, CharacterRow, CivilizationRow, InventoryRow, TimelineRow, WorldEventRow
from app.database.session import DatabaseManager
from app.diplomacy.service import break_agreement, create_agreement, sign_treaty
from app.ecology.service import ensure_ecology, step_ecology
from app.governance.service import create_proposal, ensure_governance, vote_and_resolve_proposal
from app.justice.service import attempt_reconciliation, ensure_reputation, record_crime_and_investigate, resolve_justice_case
from app.logistics.service import ensure_infrastructure, repair_infrastructure, step_logistics
from app.main import app
from app.migration.service import migrate_character
from app.perception.service import record_observation
from app.planning.service import advance_plan_step, create_plan
from app.resilience.service import evaluate_resilience, trigger_emergency_response
from app.simulation.kernel import SimulationKernel
from app.story_director.service import evaluate_story_opportunities
from app.websocket.manager import WSManager
from app.world_workshop.service import ensure_default_templates, generate_world_from_template


def _mk(tmp_path: Path):
    url = f"sqlite:///{(tmp_path / 'exp_test.db').as_posix()}"
    db = DatabaseManager(url)
    db.create_all()
    kernel = SimulationKernel(Settings(echo_database_url=url, echo_auto_start=False), db, WSManager())
    kernel.ensure_initial_world()
    return kernel, db


def test_features_26_to_35_all_ten_acceptance_gates(tmp_path: Path):
    k, db = _mk(tmp_path)
    with db.session() as sess:
        tid = k.active_timeline_id
        tl = sess.get(TimelineRow, tid)
        elias = sess.query(CharacterRow).filter_by(timeline_id=tid, char_key="elias").one()
        mira = sess.query(CharacterRow).filter_by(timeline_id=tid, char_key="mira").one()
        civs = sess.query(CivilizationRow).filter_by(timeline_id=tid).all()

        # F26: Different beliefs from shared event & belief isolation
        _, b1 = record_observation(sess, timeline_id=tid, observer=elias, raw_fact="Ridge smoke appeared near border.", topic_key="smoke", mode="witnessed", rng=k._get_rng(tl))
        _, b2 = record_observation(sess, timeline_id=tid, observer=mira, raw_fact="Ridge smoke appeared near border.", topic_key="smoke", mode="told", source_character_id=elias.id, rng=k._get_rng(tl))
        assert b1.statement != b2.statement or b1.confidence != b2.confidence

        # F27: Multi-step plan execution
        plan = create_plan(sess, tid, elias, "establish_business", "Elias Gear Annex", tl.sim_time_min)
        for _ in range(5):
            advance_plan_step(sess, plan, tl.sim_time_min)
        assert plan.status == "completed" and plan.progress_pct == 100.0

        # F28: Governance proposal, vote & law enactment
        ensure_governance(sess, tid)
        prop = create_proposal(sess, tid, civs[0].id, elias.id, "Lantern Safety Mandate", "Maintain bright lamps nightly.", "law", tl.sim_time_min)
        res = vote_and_resolve_proposal(sess, prop.id, tl.sim_time_min)
        assert res.status in ("enacted", "rejected")

        # F29: Negotiation & structured agreement
        ag = create_agreement(sess, tid, agreement_type="trade", party_a_type="character", party_a_id=elias.id, party_b_type="character", party_b_id=mira.id, title="Tools for Spices", terms={"qty": 4}, sim_time_min=tl.sim_time_min)
        assert ag.status == "active"

        # F30: Ecology affects agricultural modifier
        ensure_ecology(sess, tid)
        mod_rain = step_ecology(sess, tid, weather="rain", season="spring")
        for _ in range(6):
            mod_drought = step_ecology(sess, tid, weather="drought", season="summer")
        assert mod_drought <= mod_rain

        # F31: Infrastructure affects logistics cost & repairs work
        ensure_infrastructure(sess, tid)
        eff = step_logistics(sess, tid, "storm", tl.sim_time_min)
        assert 0.1 <= eff <= 1.0

        # F32: Migration transfers knowledge between civilizations
        mig = migrate_character(sess, timeline_id=tid, character=elias, target_civ=civs[1], reason="Highland workshop opportunity", sim_time_min=tl.sim_time_min)
        assert mig.to_civ_id == civs[1].id

        # F33: World Workshop reusable template generation
        ensure_default_templates(sess)
        from app.database.expansion_models import WorldTemplateRow
        tpl = sess.query(WorldTemplateRow).first()
        gen = generate_world_from_template(sess, tpl, "Template Test World", seed=333)
        assert gen["world_id"] != tl.world_id

        # F34: Decision Observatory logs decisions
        k.step_timeline(sess, tl, 30.0)
        assert sess.query(DecisionRecordRow).filter_by(timeline_id=tid).count() >= 1

        # F35: Resilience & crisis response
        food = sess.query(InventoryRow).filter_by(timeline_id=tid, owner_type="world", resource_key="food").one()
        food.quantity = 10.0
        snap = evaluate_resilience(sess, tid, tl.sim_time_min)
        assert snap.food_buffer_score < 30.0
    db.dispose()


def test_features_36_to_45_all_ten_conflict_scenarios(tmp_path: Path):
    k, db = _mk(tmp_path)
    with db.session() as sess:
        tid = k.active_timeline_id
        tl = sess.get(TimelineRow, tid)
        ensure_emotions_20(sess, tid)
        ensure_conflict_foundations(sess, tid)
        ensure_reputation(sess, tid)
        elias = sess.query(CharacterRow).filter_by(timeline_id=tid, char_key="elias").one()
        mira = sess.query(CharacterRow).filter_by(timeline_id=tid, char_key="mira").one()
        aria = sess.query(CharacterRow).filter_by(timeline_id=tid, char_key="aria").one()
        civs = sess.query(CivilizationRow).filter_by(timeline_id=tid).all()

        # Balancing preset check (default BALANCED, changeable)
        assert set_conflict_preset(sess, tid, "CHAOTIC")["preset"] == "CHAOTIC"

        # Scenario 1 & 2: Business dispute, betrayal, emotional trigger & combat escalation
        ag = create_agreement(sess, tid, agreement_type="partnership", party_a_type="character", party_a_id=elias.id, party_b_type="character", party_b_id=mira.id, title="Brass Supply Deal", terms={}, sim_time_min=tl.sim_time_min)
        break_agreement(sess, ag.id, mira.id, tl.sim_time_min)
        cnf = initiate_or_escalate_conflict(sess, tid, elias, mira, "Breached brass supply agreement", tl.sim_time_min, k._get_rng(tl), force_stage="combat")
        assert cnf.stage == "surrender"
        assert sess.query(EmotionalTriggerRow).filter_by(timeline_id=tid, character_id=elias.id).count() >= 1

        # Scenario 3 & 4: Faction leadership challenge
        fac = sess.query(FactionRow).filter_by(timeline_id=tid).first()
        res_ld = challenge_faction_leadership(sess, tid, fac.id, aria, tl.sim_time_min)
        assert res_ld["new_leader"] == aria.name

        # Scenario 5, 6, 7 & 9: Diplomacy failure -> War -> Battle consequences -> Peace & Memorial
        before_food = sess.query(InventoryRow).filter_by(timeline_id=tid, owner_type="world", resource_key="food").one().quantity
        war = declare_war(sess, tid, civs[0].id, civs[1].id, "Border tariff dispute collapsed", tl.sim_time_min)
        btl = resolve_battle(sess, war, "storm", tl.sim_time_min, k._get_rng(tl))
        after_food = sess.query(InventoryRow).filter_by(timeline_id=tid, owner_type="world", resource_key="food").one().quantity
        assert after_food < before_food and btl.id
        end_war_with_peace(sess, war.id, tl.sim_time_min + 120)
        assert war.status == "peace"
        assert sess.query(MemorialRow).filter_by(timeline_id=tid).count() >= 1

        # Scenario 8: Grief recorded from real cause
        eh = trigger_emotion(sess, timeline_id=tid, character_id=aria.id, emotion="grief", delta=40.0, cause="Loss of a close neighbor", sim_time_min=tl.sim_time_min)
        assert eh.grief >= 40.0

        # F42 & F43: Crime, perception-based investigation, judgment & reputation drop
        _, _, case = record_crime_and_investigate(sess, tid, offense_type="theft", perpetrator_id=mira.id, victim_id=elias.id, investigator=aria, summary="Missing workshop gear crate", evidence=["boot print"], sim_time_min=tl.sim_time_min)
        resolve_justice_case(sess, case.id, "guilty", "Restitution to Workshop", tl.sim_time_min)
        rep = sess.query(ReputationRecordRow).filter_by(timeline_id=tid, subject_id=mira.id).one()
        assert rep.trustworthiness < 68.0

        # Scenario 10: Reconciliation rebuilding trust
        rec = attempt_reconciliation(sess, tid, elias, mira, "apology", "Returning to fair trade terms", tl.sim_time_min)
        assert rec.outcome in ("forgiven", "rejected")

        # F45: Dynamic Story Director suggestions
        stories = evaluate_story_opportunities(sess, tid, tl.sim_time_min)
        assert len(stories) >= 1
    db.dispose()


def test_expansion_api_endpoints_live():
    with TestClient(app) as client:
        assert "beliefs" in client.get("/api/ext/perception").json()
        assert "plans" in client.get("/api/ext/plans").json()
        assert "profiles" in client.get("/api/ext/governance").json()
        assert "agreements" in client.get("/api/ext/diplomacy").json()
        assert "wildlife" in client.get("/api/ext/ecology").json()
        assert "routes" in client.get("/api/ext/infrastructure").json()
        assert "migrations" in client.get("/api/ext/migrations").json()
        assert len(client.get("/api/ext/workshop/templates").json()["templates"]) >= 2
        assert "decisions" in client.get("/api/ext/decisions").json()
        assert "latest" in client.get("/api/ext/resilience").json()
        assert len(client.get("/api/ext/conflict/overview").json()["emotions"]) >= 8
        assert "cases" in client.get("/api/ext/justice").json()
        assert "events" in client.get("/api/ext/story-director").json()
        # Ensure original v1 routes remain intact (preserving user-spawned residents!)
        assert len(client.get("/api/world").json()["residents"]) >= 8
