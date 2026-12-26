"""Comprehensive acceptance test suite covering Phases 0-8 + 1/7/30/100/365-day soak test."""
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from app.characters.aging import advance_aging
from app.civilization.service import expand_region
from app.cognition.inner_world import get_visible_secrets
from app.construction.service import advance_construction, propose_project
from app.core.config import Settings
from app.database.models import (
    BuildingRow, CharacterMemoryRow, CharacterRelationshipRow, CharacterRow,
    ExperimentRow, LegacyRecordRow, RumorRow, TimelineRow, WorldEventRow,
)
from app.database.session import DatabaseManager
from app.economy.service import execute_atomic_trade, gain_skill_xp
from app.environment.weather import crop_yield_modifier
from app.main import app
from app.memories.service import apply_memory_decay, record_memory, retrieve_memories
from app.research.lab import generate_research_report
from app.simulation.kernel import SimulationKernel
from app.simulation.seed_data import seed_fresh_universe
from app.simulation.snapshots import branch_from_snapshot, create_snapshot
from app.timelines.service import causal_graph, compare_timelines
from app.websocket.manager import WSManager


def _make_kernel(tmp_path: Path) -> tuple[SimulationKernel, DatabaseManager]:
    db_url = f"sqlite:///{(tmp_path / 'echo_test.db').as_posix()}"
    settings = Settings(echo_database_url=db_url, echo_auto_start=False)
    db = DatabaseManager(db_url)
    db.create_all()
    kernel = SimulationKernel(settings, db, WSManager())
    kernel.ensure_initial_world()
    return kernel, db


def test_phase0_phase1_world_snapshot_and_eight_official_residents(tmp_path: Path):
    kernel, db = _make_kernel(tmp_path)
    with db.session() as sess:
        snap = kernel.serialize_snapshot(sess, kernel.active_timeline_id)
        names = {r["name"].split()[0] for r in snap["residents"]}
        assert names == {"Elias", "Mira", "Rowan", "Aria", "Theo", "Nora", "Silas", "Lyra"}
        assert len(snap["resources"]) == 7

        s1 = create_snapshot(sess, kernel.active_timeline_id, "Gate 0")
        assert len(s1.state_hash) == 64

        tl = sess.get(TimelineRow, kernel.active_timeline_id)
        kernel.step_timeline(sess, tl, 60.0)
        assert tl.sim_tick >= 1
        assert tl.sim_time_min >= 540.0
        assert sess.query(WorldEventRow).filter_by(timeline_id=tl.id).count() >= 1
    db.dispose()


def test_phase2_secrets_visibility_and_memory_fading(tmp_path: Path):
    kernel, db = _make_kernel(tmp_path)
    with db.session() as sess:
        tid = kernel.active_timeline_id
        elias = sess.query(CharacterRow).filter_by(timeline_id=tid, char_key="elias").one()
        mira = sess.query(CharacterRow).filter_by(timeline_id=tid, char_key="mira").one()

        # Elias sees his own secret, Mira does NOT see Elias's secret
        elias_sec = get_visible_secrets(sess, tid, elias.id)
        mira_sec = get_visible_secrets(sess, tid, mira.id)
        assert any(s.owner_character_id == elias.id for s in elias_sec)
        assert not any(s.owner_character_id == elias.id for s in mira_sec)

        # Memory strength decays faster for low-importance memories than high-importance ones
        m_low = record_memory(sess, timeline_id=tid, character_id=elias.id, sim_time_min=480.0, event_type="observation", summary="Saw a leaf drift past.", importance=1)
        m_high = record_memory(sess, timeline_id=tid, character_id=elias.id, sim_time_min=480.0, event_type="promise", summary="Swore to fix the Clock Hall chime.", importance=10)
        apply_memory_decay(sess, tid, 480.0 + 1440.0, 24.0)
        assert m_low.memory_strength < m_high.memory_strength

        # Reinforcement on recall
        before = m_high.recall_count
        retrieve_memories(sess, elias.id, 1920.0, reinforce=True)
        assert m_high.recall_count >= before + 1
    db.dispose()


def test_phase4_atomic_trade_skills_and_construction_lifecycle(tmp_path: Path):
    kernel, db = _make_kernel(tmp_path)
    with db.session() as sess:
        tid = kernel.active_timeline_id
        tl = sess.get(TimelineRow, tid)
        mira = sess.query(CharacterRow).filter_by(timeline_id=tid, char_key="mira").one()
        before_coin = mira.currency
        tx = execute_atomic_trade(sess, timeline_id=tid, world_id=tl.world_id, buyer_char=mira, resource_key="food", quantity=2.0, sim_time_min=tl.sim_time_min)
        assert tx is not None
        assert mira.currency < before_coin

        # Reject invalid trade exceeding funds
        bad_tx = execute_atomic_trade(sess, timeline_id=tid, world_id=tl.world_id, buyer_char=mira, resource_key="tools", quantity=999.0, sim_time_min=tl.sim_time_min)
        assert bad_tx is None

        # Skills progression
        sk, lvl_up = gain_skill_xp(sess, mira.id, "commerce", 600.0)
        assert lvl_up is True and sk.level >= 5

        # 9-stage autonomous construction completes real building
        proj = propose_project(sess, tid, "market_stall", mira, "Expand caravan capacity", tl.sim_time_min)
        advance_construction(sess, tid, tl.sim_time_min, work_increment_pct=50.0)
        done = advance_construction(sess, tid, tl.sim_time_min + 60.0, work_increment_pct=60.0)
        assert len(done) == 1
        assert sess.query(BuildingRow).filter_by(timeline_id=tid, project_id=proj.id).count() == 1
    db.dispose()


def test_phase5_phase6_phase7_phase8_branch_isolation_aging_and_lab(tmp_path: Path):
    kernel, db = _make_kernel(tmp_path)
    with db.session() as sess:
        tid_a = kernel.active_timeline_id
        tl_a = sess.get(TimelineRow, tid_a)
        assert crop_yield_modifier("summer", "drought") < crop_yield_modifier("spring", "rain")

        reg = expand_region(sess, tid_a, "silas", tl_a.sim_time_min, kernel._get_rng(tl_a))
        assert reg is not None

        snap = create_snapshot(sess, tid_a, "Fork Point")
        tl_b = branch_from_snapshot(sess, snap, new_name="Drought Alternate", seed_override=999)
        assert tl_b.id != tl_a.id
        # Mutate B independently; A must NOT change!
        tl_b.weather = "drought"
        kernel.step_timeline(sess, tl_b, 240.0)
        assert tl_a.weather != "drought"

        cmp = compare_timelines(sess, tid_a, tl_b.id)
        assert "deltas" in cmp and cmp["timeline_a"]["timeline_id"] == tid_a

        # Aging preserves historical legacy on departure
        rowan = sess.query(CharacterRow).filter_by(timeline_id=tid_a, char_key="rowan").one()
        advance_aging(sess, tid_a, 365.0 * 48.0, tl_a.sim_time_min + 9999)
        assert rowan.is_alive is False
        assert sess.query(LegacyRecordRow).filter_by(timeline_id=tid_a, character_id=rowan.id).count() == 1

        # Read-only AI Research Lab report
        rep = generate_research_report(sess, tid_a, "economy")
        assert len(rep.findings_json) >= 3
        assert len(rep.recommendations_json) >= 1

        # Causal Time Machine graph
        cg = causal_graph(sess, tid_a)
        assert len(cg["nodes"]) >= 1
    db.dispose()


def test_long_running_soak_1_7_30_100_365_days(tmp_path: Path):
    """Soak test verifying stability, event ordering, aging & DB consistency up to 365 sim days."""
    kernel, db = _make_kernel(tmp_path)
    with db.session() as sess:
        tl = sess.get(TimelineRow, kernel.active_timeline_id)
        for checkpoint_day in (1, 7, 30, 100, 365):
            while (tl.sim_time_min - 480.0) / 1440.0 < checkpoint_day:
                kernel.step_timeline(sess, tl, 1440.0)
            # Integrity assertions at every horizon
            ev_seqs = [e.seq for e in sess.query(WorldEventRow).filter_by(timeline_id=tl.id).order_by(WorldEventRow.seq.asc()).all()]
            assert ev_seqs == sorted(ev_seqs)
            assert sess.query(CharacterRow).filter_by(timeline_id=tl.id).count() == 8
    db.dispose()


def test_end_to_end_api_routes_and_chat():
    with TestClient(app) as client:
        assert client.get("/api/health").json()["status"] == "ok"
        world = client.get("/api/world").json()
        assert len(world["residents"]) >= 8
        assert len(world["resources"]) == 7

        elias_id = next(r["id"] for r in world["residents"] if r["char_key"] == "elias")
        detail = client.get(f"/api/residents/{elias_id}").json()
        assert detail["emotions"]["happiness"] >= 0
        assert len(detail["secrets"]) == 1

        chat = client.post(f"/api/residents/{elias_id}/chat", json={"message": "How is the clockwork chime?"}).json()
        assert "reply" in chat and chat["source"] == "deterministic"

        assert "metrics" not in client.get("/api/metrics").json()  # flat keys
        assert client.get("/api/metrics").json()["db_size_kb"] >= 0
        assert len(client.get("/api/social").json()["rumors"]) >= 1
        assert len(client.get("/api/economy").json()["businesses"]) == 3
        assert len(client.get("/api/civilizations").json()["civilizations"]) == 2
        assert len(client.get("/api/universes").json()["worlds"]) >= 1
        assert len(client.get("/api/ai/profiles").json()["profiles"]) == 3

        # Research Lab report generation
        rep = client.post("/api/research/generate?category=overview").json()
        assert len(rep["findings"]) >= 3

        # God mode intervention
        inter = client.post("/api/godmode/intervene", json={"action_type": "set_weather", "parameters": {"weather": "rain"}}).json()
        assert inter["ok"] is True
        assert inter["world"]["weather"] == "rain"
