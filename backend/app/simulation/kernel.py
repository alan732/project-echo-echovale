"""Authoritative modular-monolith Simulation Kernel orchestrating all 25 Project Echo systems."""
from __future__ import annotations

import asyncio
import logging
import math
import time
import uuid
from typing import Any

from sqlalchemy.orm import Session

from app.ai.provider import (
    AIChatReplySchema,
    AIDecisionSchema,
    AIQueue,
    call_structured_json,
    resolve_profile,
    serialize_profile,
)
from app.characters.aging import advance_aging
from app.civilization.service import (
    expand_region,
    maybe_make_discovery,
    run_diplomacy_step,
    spread_discovery,
)
from app.cognition.inner_world import disclose_secret, update_emotions
from app.construction.service import advance_construction, propose_project
from app.core.config import Settings
from app.core.rng import DeterministicRNG
from app.database.models import (
    BuildingRow, BusinessRow, CharacterEmotionRow, CharacterGoalRow,
    CharacterKnowledgeRow, CharacterNeedRow, CharacterRelationshipRow,
    CharacterRow, CharacterSecretRow, CharacterSkillRow, CharacterTraitRow,
    ConversationMessageRow, ConversationRow, ExperimentMetricRow, ExperimentRow,
    ExperimentRunRow, InventoryRow, LanguageTermRow, LocationRow, MemorySummaryRow,
    RumorRow, TimelineRow, WorldEventRow, WorldRegionRow, WorldRow, WorldSnapshotRow,
)
from app.database.session import DatabaseManager
from app.economy.service import (
    adjust_world_resource, execute_atomic_trade, gain_skill_xp, recalc_market_prices,
)
from app.environment.weather import crop_yield_modifier, update_environment
from app.memories.service import apply_memory_decay, record_memory, retrieve_memories
from app.simulation.events import emit_event
from app.simulation.pathfinding import find_path, step_path
from app.simulation.seed_data import seed_fresh_universe
from app.simulation.snapshots import branch_from_snapshot, create_snapshot
from app.simulation.world_data import BUILDING_CATALOGUE, LOCATIONS_BY_KEY, dist_xz
from app.social.service import (
    adopt_or_coin_language_term, observe_tradition, transmit_rumor, update_relationship,
)
from app.websocket.manager import WSManager
from app.conflict.emotions import ensure_emotions_20, regulate_emotions
from app.conflict.engine import ensure_conflict_foundations, get_conflict_config, heal_injuries, initiate_or_escalate_conflict, resolve_battle
from app.database.expansion_models import CharacterPlanRow, WarRecordRow
from app.decision_observatory.service import log_decision
from app.ecology.service import ensure_ecology, step_ecology
from app.governance.service import ensure_governance
from app.justice.service import ensure_reputation
from app.logistics.service import ensure_infrastructure, step_logistics
from app.perception.service import record_observation
from app.planning.service import advance_plan_step
from app.resilience.service import evaluate_resilience
from app.story_director.service import evaluate_story_opportunities
from app.world_workshop.service import ensure_default_templates

logger = logging.getLogger("echo.kernel")


def format_sim_time(sim_time_min: float) -> tuple[int, float, str]:
    day = int(sim_time_min // 1440) + 1
    mod = sim_time_min % 1440
    return day, mod, f"Day {day} · {int(mod // 60):02d}:{int(mod % 60):02d}"


def _clamp(v: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, v))


class SimulationKernel:
    """Backend-authoritative simulation engine managing worlds, timelines, ticks, AI queue & persistence."""

    def __init__(self, settings: Settings, db: DatabaseManager, ws: WSManager):
        self.settings = settings
        self.db = db
        self.ws = ws
        self.ai_queue = AIQueue(max_concurrency=settings.ai_max_concurrency)
        self.active_world_id: str | None = None
        self.active_timeline_id: str | None = None
        self._loop_task: asyncio.Task | None = None
        self._running = False
        self._tick_counter = 0
        self._last_ws_push = 0.0
        self._last_tick_ms = 0.0
        self._conv_cooldown: dict[str, float] = {}
        self._rng_cache: dict[str, DeterministicRNG] = {}

    def _get_rng(self, tl: TimelineRow) -> DeterministicRNG:
        if tl.id not in self._rng_cache:
            self._rng_cache[tl.id] = DeterministicRNG(seed=tl.rng_seed, state_b64=tl.rng_state_b64)
        return self._rng_cache[tl.id]

    async def start(self) -> None:
        self.ensure_initial_world()
        self.ai_queue.start()
        self._running = True
        self._loop_task = asyncio.create_task(self._tick_loop())

    async def stop(self) -> None:
        self._running = False
        if self._loop_task:
            self._loop_task.cancel()
            try:
                await self._loop_task
            except asyncio.CancelledError:
                pass
        await self.ai_queue.stop()
        if self.active_timeline_id:
            with self.db.session() as sess:
                tl = sess.get(TimelineRow, self.active_timeline_id)
                if tl and tl.id in self._rng_cache:
                    tl.rng_state_b64 = self._rng_cache[tl.id].dump_state()

    def ensure_initial_world(self) -> tuple[str, str]:
        with self.db.session() as sess:
            world = sess.query(WorldRow).order_by(WorldRow.created_at.asc()).first()
            if not world:
                world, tl = seed_fresh_universe(sess, world_name="Echovale", timeline_name="Prime Timeline", seed=42)
                emit_event(
                    sess, tl, event_type="WORLD_FOUNDED", category="system",
                    title="Echovale awakens",
                    details="Eight autonomous residents begin spring life across Town Square, Workshop, Gardens, Marketplace, and Residential Area.",
                    source_mode="system", importance=8,
                )
                create_snapshot(sess, tl.id, label="Founding Snapshot (Day 1)")
                self.active_world_id = world.id
                self.active_timeline_id = tl.id
                return world.id, tl.id

            self.active_world_id = world.id
            tl_id = world.active_timeline_id
            tl = sess.get(TimelineRow, tl_id) if tl_id else sess.query(TimelineRow).filter_by(world_id=world.id).first()
            if not tl:
                _, tl = seed_fresh_universe(sess, world_name=world.name, timeline_name="Prime Timeline", seed=world.seed)
                world.active_timeline_id = tl.id
            self.active_timeline_id = tl.id
            return world.id, tl.id

    def switch_timeline(self, timeline_id: str) -> dict:
        with self.db.session() as sess:
            tl = sess.get(TimelineRow, timeline_id)
            if not tl:
                raise ValueError("Timeline not found")
            self.active_world_id = tl.world_id
            self.active_timeline_id = tl.id
            w = sess.get(WorldRow, tl.world_id)
            if w:
                w.active_timeline_id = tl.id
            return self.serialize_snapshot(sess, tl.id)

    async def _tick_loop(self) -> None:
        dt_real = max(0.15, self.settings.echo_tick_interval_seconds)
        while self._running:
            try:
                await asyncio.sleep(dt_real)
                if not self.active_timeline_id:
                    continue
                t0 = time.perf_counter()
                pushed = None
                with self.db.session() as sess:
                    tl = sess.get(TimelineRow, self.active_timeline_id)
                    if tl and tl.status == "running":
                        sim_dt = self.settings.echo_sim_minutes_per_tick_1x * float(tl.speed)
                        self.step_timeline(sess, tl, sim_dt, allow_ai=True)
                        self._tick_counter += 1
                        if self._tick_counter % self.settings.echo_checkpoint_every_ticks == 0:
                            tl.rng_state_b64 = self._get_rng(tl).dump_state()
                        if tl.sim_tick % max(1, int(self.settings.echo_snapshot_every_sim_minutes / max(0.5, sim_dt))) == 0:
                            create_snapshot(sess, tl.id, label=f"Auto Checkpoint Day {int(tl.sim_time_min//1440)+1}")
                        if time.time() - self._last_ws_push >= 0.25:
                            self._last_ws_push = time.time()
                            pushed = self.serialize_snapshot(sess, tl.id)
                self._last_tick_ms = round((time.perf_counter() - t0) * 1000.0, 2)
                if pushed:
                    await self.ws.broadcast({"type": "world_state", "payload": pushed})
            except asyncio.CancelledError:
                break
            except Exception:
                logger.exception("Simulation tick error")

    def step_timeline(
        self,
        sess: Session,
        tl: TimelineRow,
        sim_dt_min: float,
        *,
        allow_ai: bool = False,
        ai_candidates: list[tuple[str, str, str]] | None = None,
    ) -> dict[str, int]:
        """Advance a single timeline deterministically by sim_dt_min minutes (usable in live loop, steps & soak tests)."""
        rng = self._get_rng(tl)
        tl.sim_tick += 1
        prev_time = tl.sim_time_min
        tl.sim_time_min += sim_dt_min
        hours_dt = sim_dt_min / 60.0
        days_dt = sim_dt_min / 1440.0
        _, minute_of_day, _ = format_sim_time(tl.sim_time_min)

        # Periodic environment update & memory decay
        crossed_hour = int(tl.sim_time_min // 60) != int(prev_time // 60)
        crossed_day = int(tl.sim_time_min // 1440) != int(prev_time // 1440)
        if crossed_hour:
            if update_environment(sess, tl, rng, record_history=True):
                emit_event(
                    sess, tl, event_type="WEATHER_CHANGED", category="environment",
                    title=f"Weather shifted to {tl.weather}",
                    details=f"{tl.season.title()} conditions: {tl.temperature_c}°C, wind {tl.wind_kph} km/h.",
                    source_mode="system", importance=4,
                )
            apply_memory_decay(sess, tl.id, tl.sim_time_min, 1.0)
            recalc_market_prices(sess, tl.id)
            # Expansion hooks (Features 26-45)
            ensure_emotions_20(sess, tl.id)
            regulate_emotions(sess, tl.id, 1.0, tl.sim_time_min)
            heal_injuries(sess, tl.id, 1.0)
            step_ecology(sess, tl.id, weather=tl.weather, season=tl.season, sim_time_min=tl.sim_time_min)
            step_logistics(sess, tl.id, tl.weather, tl.sim_time_min)

        if crossed_day:
            aging_msgs = advance_aging(sess, tl.id, 1.0, tl.sim_time_min)
            for msg in aging_msgs:
                emit_event(sess, tl, event_type="CHARACTER_AGED", category="history", title=msg, details=msg, importance=8, source_mode="system")
            dip = run_diplomacy_step(sess, tl.id, rng)
            if dip and rng.random() < 0.35:
                emit_event(sess, tl, event_type="DIPLOMACY_UPDATED", category="civilization", title=f"Diplomacy: {dip.stance.replace('_', ' ').title()}", details=dip.last_event_summary, importance=5, source_mode="system")
            # Occasional organic region exploration
            if rng.random() < 0.25:
                reg = expand_region(sess, tl.id, None, tl.sim_time_min, rng)
                if reg:
                    emit_event(sess, tl, event_type="REGION_DISCOVERED", category="civilization", title=f"Discovered {reg.name}", details=f"New {reg.biome} region ({reg.climate}) charted with resources.", importance=8, source_mode="deterministic")
            # Check autonomous construction completion/progression
            done_projects = advance_construction(sess, tl.id, tl.sim_time_min, work_increment_pct=18.0)
            for p in done_projects:
                emit_event(sess, tl, event_type="BUILDING_COMPLETED", category="construction", title=f"Completed {p.name}", details=p.reason, location_id=p.location_id, importance=9, source_mode="deterministic")
            # Autonomous proposal when village stock is healthy
            if rng.random() < 0.35:
                wood_inv = sess.query(InventoryRow).filter_by(timeline_id=tl.id, owner_type="world", resource_key="wood").first()
                if wood_inv and wood_inv.quantity > 40:
                    btype = rng.choice(list(BUILDING_CATALOGUE.keys()))
                    builder = sess.query(CharacterRow).filter_by(timeline_id=tl.id, profession="Builder", is_alive=True).first()
                    if builder:
                        proj = propose_project(sess, tl.id, btype, builder, f"Community expansion proposed for {BUILDING_CATALOGUE[btype]['name']}.", tl.sim_time_min)
                        if proj.stage == "proposed":
                            emit_event(sess, tl, event_type="PROJECT_PROPOSED", category="construction", title=f"{builder.name} proposed {proj.name}", details=proj.reason, source_entity_id=builder.id, location_id=proj.location_id, importance=7)
            # Expansion daily hooks: plans, governance, resilience, active wars, Story Director
            ensure_governance(sess, tl.id)
            ensure_conflict_foundations(sess, tl.id)
            ensure_reputation(sess, tl.id)
            ensure_default_templates(sess)
            for pl in sess.query(CharacterPlanRow).filter_by(timeline_id=tl.id, status="active").all():
                advance_plan_step(sess, pl, tl.sim_time_min)
            evaluate_resilience(sess, tl.id, tl.sim_time_min)
            evaluate_story_opportunities(sess, tl.id, tl.sim_time_min)
            for war in sess.query(WarRecordRow).filter_by(timeline_id=tl.id, status="active").all():
                if war.aggressor_exhaustion < 85 and war.defender_exhaustion < 85 and rng.random() < 0.45:
                    resolve_battle(sess, war, tl.weather, tl.sim_time_min, rng)

        food_inv = sess.query(InventoryRow).filter_by(timeline_id=tl.id, owner_type="world", resource_key="food").first()
        food_low = bool(food_inv and food_inv.quantity < 28)

        chars = sess.query(CharacterRow).filter_by(timeline_id=tl.id, is_alive=True).order_by(CharacterRow.char_key).all()
        actions_resolved = 0

        for c in chars:
            if c.speech_bubble and tl.sim_time_min >= c.speech_expires_sim_min:
                c.speech_bubble = None
            needs = sess.get(CharacterNeedRow, c.id)
            traits = sess.get(CharacterTraitRow, c.id)
            em = sess.get(CharacterEmotionRow, c.id)
            if not needs or not traits or not em:
                continue

            # Physiological needs evolution
            h_rate = 4.0 if c.current_activity in ("work", "gather_resource", "build") else 2.5
            e_rate = -4.6 if c.current_activity in ("work", "gather_resource", "build") else -2.5
            s_rate = -2.4
            if c.current_activity == "rest":
                e_rate, h_rate = 19.0, 1.3
            elif c.current_activity == "eat":
                h_rate, e_rate = -36.0, 3.0
            elif c.current_activity in ("socialize", "converse", "help_resident"):
                s_rate = 24.0
            needs.hunger = round(_clamp(needs.hunger + h_rate * hours_dt), 1)
            needs.energy = round(_clamp(needs.energy + e_rate * hours_dt), 1)
            needs.social = round(_clamp(needs.social + s_rate * hours_dt), 1)
            indoor = bool(LOCATIONS_BY_KEY.get(c.current_location, {}).get("indoor", False))
            needs.shelter = 95.0 if indoor else (55.0 if tl.weather == "rain" else (30.0 if tl.weather == "storm" else 85.0))
            update_emotions(em, needs, traits, weather=tl.weather, indoor=indoor, food_low=food_low, hours_dt=hours_dt)

            # Movement along path
            if c.is_moving and c.path_json:
                nx, ny, nz, rem_path, yaw, arrived = step_path(c.pos_x, c.pos_y, c.pos_z, c.path_json, 3.4 * sim_dt_min)
                c.pos_x, c.pos_y, c.pos_z = nx, ny, nz
                c.path_json = rem_path
                if yaw != 0.0:
                    c.facing_angle = yaw
                if arrived:
                    c.is_moving = False
                    if c.activity_target_loc:
                        c.current_location = c.activity_target_loc
                continue

            # Stationary activity countdown
            c.action_remaining_min -= sim_dt_min
            if c.action_remaining_min <= 0:
                self._complete_action(sess, tl, c, needs, em, traits, rng)
                self._decide_next_action(sess, tl, c, needs, em, traits, minute_of_day, food_low, rng, allow_ai=allow_ai)
                actions_resolved += 1

        # Spontaneous conversations, rumors, language & discoveries
        convs = self._maybe_converse(sess, tl, chars, rng)
        sess.flush()
        return {"ticks": 1, "actions": actions_resolved, "conversations": convs}

    def _complete_action(self, sess: Session, tl: TimelineRow, c: CharacterRow, needs: CharacterNeedRow, em: CharacterEmotionRow, traits: CharacterTraitRow, rng: DeterministicRNG) -> None:
        act = c.current_activity
        crop_mult = crop_yield_modifier(tl.season, tl.weather)

        if act == "work":
            if c.profession == "Farmer":
                gain = round(2.8 * crop_mult, 1)
                adjust_world_resource(sess, tl.id, "food", gain)
                gain_skill_xp(sess, c.id, "farming", 12.0)
                c.currency = round(c.currency + 2.5, 2)
                em.achievement = _clamp(em.achievement + 6.0)
            elif c.profession == "Inventor":
                adjust_world_resource(sess, tl.id, "building_materials", 1.2)
                gain_skill_xp(sess, c.id, "invention", 14.0)
                c.currency = round(c.currency + 3.0, 2)
                if rng.random() < 0.08:
                    disc = maybe_make_discovery(sess, tl.id, c, tl.sim_time_min, rng)
                    if disc:
                        ev = emit_event(sess, tl, event_type="DISCOVERY_MADE", category="discovery", title=f"{c.name} discovered {disc.name}", details=disc.effect_summary, source_entity_id=c.id, location_id=c.current_location, importance=9)
                        record_memory(sess, timeline_id=tl.id, character_id=c.id, sim_time_min=tl.sim_time_min, event_type="achievement", summary=f"Discovered {disc.name}: {disc.effect_summary}", source_event_id=ev.id, importance=9, emotional_significance=0.85, related_location_id=c.current_location)
                        em.excitement = _clamp(em.excitement + 24.0)
            elif c.profession == "Craftsman":
                adjust_world_resource(sess, tl.id, "tools", 0.8)
                adjust_world_resource(sess, tl.id, "clothing", 0.6)
                adjust_world_resource(sess, tl.id, "wood", -1.2)
                gain_skill_xp(sess, c.id, "crafting", 12.0)
                c.currency = round(c.currency + 3.2, 2)
            elif c.profession == "Merchant":
                adjust_world_resource(sess, tl.id, "currency", 2.0)
                gain_skill_xp(sess, c.id, "commerce", 12.0)
                c.currency = round(c.currency + 4.0, 2)
            elif c.profession == "Cook":
                adjust_world_resource(sess, tl.id, "food", 1.4)
                gain_skill_xp(sess, c.id, "cooking", 11.0)
                c.currency = round(c.currency + 2.2, 2)
            elif c.profession == "Builder":
                advance_construction(sess, tl.id, tl.sim_time_min, work_increment_pct=14.0)
                adjust_world_resource(sess, tl.id, "building_materials", 1.0)
                gain_skill_xp(sess, c.id, "building", 13.0)
                c.currency = round(c.currency + 2.8, 2)
            elif c.profession == "Researcher":
                gain_skill_xp(sess, c.id, "research", 14.0)
                if rng.random() < 0.09:
                    disc = maybe_make_discovery(sess, tl.id, c, tl.sim_time_min, rng)
                    if disc:
                        emit_event(sess, tl, event_type="DISCOVERY_MADE", category="discovery", title=f"{c.name} documented {disc.name}", details=disc.effect_summary, source_entity_id=c.id, location_id=c.current_location, importance=9)
            else:  # Gatherer
                adjust_world_resource(sess, tl.id, "wood", 2.4)
                adjust_world_resource(sess, tl.id, "stone", 1.6)
                gain_skill_xp(sess, c.id, "gathering", 12.0)
                c.currency = round(c.currency + 2.4, 2)

        elif act == "gather_resource":
            adjust_world_resource(sess, tl.id, "wood" if c.current_location == "bridge_dock" else "food", round(2.2 * crop_mult, 1))
            adjust_world_resource(sess, tl.id, "stone", 0.8)
            gain_skill_xp(sess, c.id, "gathering", 8.0)

        elif act == "eat":
            tx = execute_atomic_trade(sess, timeline_id=tl.id, world_id=tl.world_id, buyer_char=c, resource_key="food", quantity=1.5, sim_time_min=tl.sim_time_min, reason=f"{c.name} bought a hearth meal")
            if tx:
                needs.hunger = round(_clamp(needs.hunger - 34.0), 1)
                emit_event(sess, tl, event_type="TRADE_COMPLETED", category="economy", title=f"{c.name} bought food ({tx.total_currency} cr)", details=f"1.5 food at {tx.unit_price} cr/unit.", source_entity_id=c.id, location_id=c.current_location, importance=3)
            else:
                # Shared pantry fallback when personal coin is low
                adjust_world_resource(sess, tl.id, "food", -1.2)
                needs.hunger = round(_clamp(needs.hunger - 22.0), 1)

        elif act == "build":
            done = advance_construction(sess, tl.id, tl.sim_time_min, work_increment_pct=18.0)
            gain_skill_xp(sess, c.id, "building", 16.0)
            for p in done:
                emit_event(sess, tl, event_type="BUILDING_COMPLETED", category="construction", title=f"Completed {p.name}", details=p.reason, location_id=p.location_id, importance=9)

    def _decide_next_action(
        self, sess: Session, tl: TimelineRow, c: CharacterRow, needs: CharacterNeedRow,
        em: CharacterEmotionRow, traits: CharacterTraitRow, minute_of_day: float,
        food_low: bool, rng: DeterministicRNG, *, allow_ai: bool = False,
    ) -> None:
        is_night = minute_of_day >= 1320 or minute_of_day < 390
        is_evening = 1050 <= minute_of_day < 1320
        options: list[tuple[float, str, str, str, str]] = [
            ((100 - needs.energy) * 0.95 + (40 if is_night else 0), "rest", c.home_location, f"Resting at {LOCATIONS_BY_KEY[c.home_location]['name']}", "Restoring energy."),
            (needs.hunger * 1.15 + (14 if 700 <= minute_of_day <= 840 else 0), "eat", "marketplace", "Sharing a hearth meal at Marketplace", "Satisfying hunger with fresh loaves."),
            ((100 - needs.social) * 0.72 + traits.sociability * 28 + (18 if is_evening else 0), "socialize", "town_square", "Catching up in Town Square", "Strengthening community belonging."),
            (24 + traits.conscientiousness * 26 + (30 if food_low else 0), "gather_resource", "gardens" if rng.random() < 0.55 else "bridge_dock", "Gathering essential provisions", "Supporting Echovale supply reserves."),
            (22 + traits.curiosity * 32 + (14 if traits.risk_tolerance > 0.6 else 0), "pursue_goal", rng.choice(["guild_hall", "bridge_dock", "town_square", "gardens"]), f"Pursuing personal {c.profession.lower()} goal", "Working toward long-term ambition."),
        ]
        if not is_night:
            options.append((34 + traits.conscientiousness * 28, "work", c.work_location, f"Working at {LOCATIONS_BY_KEY[c.work_location]['name']}", f"Practicing {c.profession} duties."))
        if tl.weather in ("rain", "storm") and not LOCATIONS_BY_KEY.get(c.current_location, {}).get("indoor", False):
            sc = 50 + (1 - traits.risk_tolerance) * 35 + (15 if tl.weather == "storm" else 0)
            shelter_loc = c.work_location if LOCATIONS_BY_KEY[c.work_location]["indoor"] else "guild_hall"
            options.append((sc, "shelter", shelter_loc, f"Sheltering at {LOCATIONS_BY_KEY[shelter_loc]['name']}", "Avoiding harsh weather outdoors."))

        active_proj = sess.query(CharacterRow).filter_by(id=c.id).first()
        if active_proj and c.profession == "Builder":
            options.append((44.0, "build", "town_square", "Inspecting village construction sites", "Advancing active village builds."))

        ranked = sorted([(sc + rng.uniform(-5.5, 5.5), a, loc, lbl, intent) for sc, a, loc, lbl, intent in options], reverse=True)
        _, act, loc_key, label, intent = ranked[0]
        self._assign_action(c, act, loc_key, label, intent, rng.uniform(14.0, 26.0), rng, source="deterministic")
        # Record concise structured decision audit for Feature 34 Observatory (never hidden CoT!)
        log_decision(
            sess, timeline_id=tl.id, character_id=c.id, sim_time_min=tl.sim_time_min,
            character_state={"hunger": needs.hunger, "energy": needs.energy, "social": needs.social, "mood": em.dominant_mood},
            observations=[f"Weather is {tl.weather} ({tl.season})"],
            memories=[m["summary"] for m in retrieve_memories(sess, c.id, tl.sim_time_min, limit=2)],
            active_goals=[c.activity_label],
            available_actions=[opt[1] for opt in options],
            selected_action=act, rationale_summary=intent, validation_passed=True,
            outcome_summary=f"Scheduled {label}", source_mode="deterministic",
        )

        # Opportunistic async AI upgrade (never blocks tick loop, strictly cooldown gated)
        if allow_ai and not is_night:
            now = time.time()
            prof = resolve_profile(sess, "decision")
            if prof and (now - c.last_ai_real_ts) >= prof.decision_cooldown_s and (tl.sim_time_min - c.last_ai_sim_min) >= 24.0:
                c.last_ai_real_ts = now
                c.last_ai_sim_min = tl.sim_time_min
                prof_data = serialize_profile(prof)
                prof_data["api_key"] = prof.api_key
                ctx = {
                    "name": c.name, "profession": c.profession, "mood": em.dominant_mood,
                    "needs": {"hunger": needs.hunger, "energy": needs.energy, "social": needs.social},
                    "weather": tl.weather, "season": tl.season,
                    "recent_memories": [m["summary"] for m in retrieve_memories(sess, c.id, tl.sim_time_min, limit=3)],
                    "locations": list(LOCATIONS_BY_KEY.keys()),
                }
                cid, tid = c.id, tl.id
                self.ai_queue.enqueue(f"dec:{cid}", 2, lambda: self._run_ai_decision(tid, cid, prof_data, ctx))

    async def _run_ai_decision(self, timeline_id: str, character_id: str, profile_data: dict, ctx: dict) -> None:
        sys_p = (
            "Plan one next action for an Echovale resident. Respond with JSON ONLY. "
            "No chain-of-thought. Keys: intent_summary, action, target_location, activity_label, speech_line."
        )
        res = await call_structured_json(
            self.db.session, profile_data, system_prompt=sys_p, user_prompt=str(ctx),
            schema_cls=AIDecisionSchema, timeline_id=timeline_id, character_id=character_id, task_kind="decision",
        )
        if not res or res.target_location not in LOCATIONS_BY_KEY:
            return
        with self.db.session() as sess:
            tl = sess.get(TimelineRow, timeline_id)
            c = sess.get(CharacterRow, character_id)
            if not tl or not c or not c.is_alive:
                return
            self._assign_action(c, res.action, res.target_location, res.activity_label, res.intent_summary, 20.0, self._get_rng(tl), speech=res.speech_line, source="ai")
            emit_event(sess, tl, event_type="DECISION_PLANNED", category="decision", title=f"{c.name}: {res.activity_label}", details=res.intent_summary, source_entity_id=c.id, location_id=res.target_location, source_mode="ai", importance=6)

    def _assign_action(self, c: CharacterRow, action: str, loc_key: str, label: str, intent: str, dur: float, rng: DeterministicRNG, speech: str | None = None, source: str = "deterministic") -> None:
        loc = LOCATIONS_BY_KEY.get(loc_key, LOCATIONS_BY_KEY["town_square"])
        spot = rng.choice(loc["stand_spots"])
        tx, ty, tz = round(spot["x"] + rng.uniform(-0.4, 0.4), 2), spot["y"], round(spot["z"] + rng.uniform(-0.4, 0.4), 2)
        c.current_activity = action
        c.activity_label = label[:115]
        c.intent_summary = intent[:190]
        c.activity_target_loc = loc["key"]
        c.action_remaining_min = dur
        c.last_decision_source = source
        if speech:
            c.speech_bubble = speech[:140]
            c.speech_expires_sim_min = c.speech_expires_sim_min + dur if c.speech_expires_sim_min > 0 else 600.0
        if dist_xz(c.pos_x, c.pos_z, tx, tz) > 1.2:
            c.path_json = find_path(c.pos_x, c.pos_z, tx, ty, tz)
            c.is_moving = True
        else:
            c.path_json = []
            c.is_moving = False
            c.current_location = loc["key"]

    def _maybe_converse(self, sess: Session, tl: TimelineRow, chars: list[CharacterRow], rng: DeterministicRNG) -> int:
        for i in range(len(chars)):
            a = chars[i]
            if a.is_moving or a.current_activity == "rest":
                continue
            if tl.sim_time_min - self._conv_cooldown.get(a.id, -999) < 30:
                continue
            for j in range(i + 1, len(chars)):
                b = chars[j]
                if b.is_moving or b.current_activity == "rest":
                    continue
                if tl.sim_time_min - self._conv_cooldown.get(b.id, -999) < 30:
                    continue
                if dist_xz(a.pos_x, a.pos_z, b.pos_x, b.pos_z) <= 5.0 and rng.random() < 0.08:
                    self._conv_cooldown[a.id] = tl.sim_time_min
                    self._conv_cooldown[b.id] = tl.sim_time_min
                    self._execute_conversation(sess, tl, a, b, rng)
                    return 1
        return 0

    def _execute_conversation(self, sess: Session, tl: TimelineRow, a: CharacterRow, b: CharacterRow, rng: DeterministicRNG) -> None:
        rel = sess.query(CharacterRelationshipRow).filter_by(timeline_id=tl.id, from_character_id=a.id, to_character_id=b.id).first()
        na = sess.get(CharacterNeedRow, a.id)
        nb = sess.get(CharacterNeedRow, b.id)
        if na: na.social = _clamp(na.social + 16)
        if nb: nb.social = _clamp(nb.social + 16)
        a.facing_angle = round(math.atan2(b.pos_x - a.pos_x, b.pos_z - a.pos_z), 3)
        b.facing_angle = round(math.atan2(a.pos_x - b.pos_x, a.pos_z - b.pos_z), 3)
        # Personal-space separation so conversationalists never overlap
        dx, dz = b.pos_x - a.pos_x, b.pos_z - a.pos_z
        d = math.hypot(dx, dz)
        if 0.01 < d < 1.25:
            push = (1.25 - d) * 0.5
            ux, uz = dx / d, dz / d
            a.pos_x, a.pos_z = round(a.pos_x - ux * push, 3), round(a.pos_z - uz * push, 3)
            b.pos_x, b.pos_z = round(b.pos_x + ux * push, 3), round(b.pos_z + uz * push, 3)

        # Rumor & emergent language exchange
        rumor_res = transmit_rumor(sess, tl.id, a, b, tl.sim_time_min, rng) if rng.random() < 0.55 else None
        term = adopt_or_coin_language_term(sess, tl.id, a, b, tl.sim_time_min, rng) if rng.random() < 0.45 else None
        shared_disc = spread_discovery(sess, tl.id, a, b, tl.sim_time_min) if rng.random() < 0.35 else None

        is_disagree = rel is not None and (rel.suspicion > 35 or rel.affinity < 45) and rng.random() < 0.4
        if is_disagree:
            s_line = "We should stop postponing repairs and focus on real priorities."
            l_line = "Easy to say—rushing work only creates bigger mistakes."
            tone = "disagreement"
            update_relationship(sess, tl.id, a.id, b.id, tl.sim_time_min, f"Debated village priorities at {a.current_location}", trust_d=-2.2, affinity_d=-3.0, familiarity_d=2.4, suspicion_d=3.5)
            record_observation(sess, timeline_id=tl.id, observer=a, raw_fact=f"Disagreed with {b.name} over village priorities.", topic_key=f"dispute:{b.char_key}", mode="witnessed", location_id=a.current_location, sim_time_min=tl.sim_time_min, rng=rng)
            record_observation(sess, timeline_id=tl.id, observer=b, raw_fact=f"Disagreed with {a.name} over village priorities.", topic_key=f"dispute:{a.char_key}", mode="witnessed", location_id=b.current_location, sim_time_min=tl.sim_time_min, rng=rng)
            cfg = get_conflict_config(sess, tl.id)
            if rng.random() < cfg["personal_freq"] * 0.4:
                initiate_or_escalate_conflict(sess, tl.id, a, b, "Priority dispute during village exchange", tl.sim_time_min, rng)
        elif rumor_res and not rumor_res["withheld"]:
            s_line = f"Word around town: {rumor_res['claim'][:80]}"
            l_line = "Good to know—I'll keep an eye out." if rumor_res["accepted"] else "Hmm, I'll verify that myself before repeating it."
            tone = "curious"
            update_relationship(sess, tl.id, a.id, b.id, tl.sim_time_min, "Shared a village rumor", familiarity_d=3.0, trust_d=1.2 if rumor_res["accepted"] else -0.8)
            record_observation(sess, timeline_id=tl.id, observer=b, raw_fact=rumor_res["claim"], topic_key=f"rumor:{rumor_res['rumor_id']}", mode="told", source_character_id=a.id, location_id=b.current_location, sim_time_min=tl.sim_time_min, rng=rng)
        else:
            phrase = f" ({term.term}!)" if term else ""
            s_line = f"Good seeing you around {LOCATIONS_BY_KEY.get(a.current_location, {}).get('name', 'town')}{phrase}"
            l_line = "Likewise! Always steadying to share a quick word."
            tone = "warm"
            update_relationship(sess, tl.id, a.id, b.id, tl.sim_time_min, "Shared a friendly village exchange", trust_d=2.0, affinity_d=2.8, familiarity_d=3.2, respect_d=1.4, gratitude_d=1.8)

        a.speech_bubble, a.speech_expires_sim_min = s_line[:110], tl.sim_time_min + 14.0
        b.speech_bubble, b.speech_expires_sim_min = l_line[:110], tl.sim_time_min + 14.0

        cid = f"cnv_{uuid.uuid4().hex[:8]}"
        sess.add(ConversationRow(id=cid, timeline_id=tl.id, location_id=a.current_location, participants_json=[a.id, b.id], topic=tone, tone=tone, started_sim_time=tl.sim_time_min, is_observer_chat=False, source_mode="deterministic"))
        sess.flush()
        sess.add_all([
            ConversationMessageRow(conversation_id=cid, speaker_id=a.id, speaker_name=a.name, content=s_line, tone=tone, sim_time_min=tl.sim_time_min),
            ConversationMessageRow(conversation_id=cid, speaker_id=b.id, speaker_name=b.name, content=l_line, tone=tone, sim_time_min=tl.sim_time_min),
        ])
        ev = emit_event(sess, tl, event_type="CONVERSATION_STARTED", category="conversation", title=f"{a.name} & {b.name}", details=f"{a.name}: \"{s_line}\" — {b.name}: \"{l_line}\"", source_entity_id=a.id, location_id=a.current_location, participants=[a.id, b.id], importance=6 if (rumor_res or is_disagree) else 4)
        for ch, other in ((a, b), (b, a)):
            record_memory(sess, timeline_id=tl.id, character_id=ch.id, sim_time_min=tl.sim_time_min, event_type="unpleasant_interaction" if is_disagree else "conversation", summary=f"Talked with {other.name} about {tone}: {s_line[:70]}", source_event_id=ev.id, participants=[a.id, b.id], related_character_id=other.id, related_location_id=a.current_location, importance=6 if is_disagree else 4, emotional_significance=-0.45 if is_disagree else 0.5)
        if shared_disc:
            emit_event(sess, tl, event_type="KNOWLEDGE_SHARED", category="discovery", title=f"{a.name} taught {b.name} about {shared_disc.name}", details=shared_disc.effect_summary, participants=[a.id, b.id], causation_event_id=ev.id, causal_kind="consequence", importance=6)

    # ---------- Feature 14: Direct User-to-Resident Chat ----------

    async def chat_with_resident(self, timeline_id: str, character_id: str, message: str) -> dict:
        with self.db.session() as sess:
            tl = sess.get(TimelineRow, timeline_id)
            c = sess.get(CharacterRow, character_id)
            if not tl or not c:
                raise ValueError("Resident or timeline not found")
            em = sess.get(CharacterEmotionRow, c.id)
            traits = sess.get(CharacterTraitRow, c.id)
            mems = retrieve_memories(sess, c.id, tl.sim_time_min, limit=5, reinforce=True)
            goals = sess.query(CharacterGoalRow).filter_by(character_id=c.id, status="active").all()
            prof = resolve_profile(sess, "conversation")
            prof_data = {**serialize_profile(prof), "api_key": prof.api_key} if prof else None
            ctx = {
                "name": c.name, "profession": c.profession, "bio": c.bio,
                "mood": em.dominant_mood if em else "content",
                "values": c.personal_values_json, "goals": [g.description for g in goals],
                "memories": [m["summary"] for m in mems],
                "weather": tl.weather, "season": tl.season,
                "observer_message": message[:320],
            }
            c_name, c_mood, c_prof = c.name, em.dominant_mood if em else "content", c.profession
            c_goal = goals[0].description if goals else c.activity_label

        reply_text = None
        reply_tone = "warm"
        source = "deterministic"
        if prof_data:
            sys_p = (
                "You are roleplaying a simulated resident in Echovale (fictional character, not conscious). "
                "Respond in JSON only: {\"reply\": \"...\", \"tone\": \"warm|curious|guarded|proud|worried|playful|neutral\", \"memory_note\": \"...\"}"
            )
            ai_res = await call_structured_json(
                self.db.session, prof_data, system_prompt=sys_p, user_prompt=str(ctx),
                schema_cls=AIChatReplySchema, timeline_id=timeline_id, character_id=character_id, task_kind="conversation",
            )
            if ai_res:
                reply_text, reply_tone, source = ai_res.reply, ai_res.tone, "ai"

        if not reply_text:
            reply_text = (
                f"I hear you. Right now as Echovale's {c_prof.lower()}, I'm feeling {c_mood} "
                f"and keeping my focus on: {c_goal}. What's happening around the village?"
            )

        with self.db.session() as sess:
            tl = sess.get(TimelineRow, timeline_id)
            c = sess.get(CharacterRow, character_id)
            if not tl or not c:
                raise ValueError("Missing entity")
            cnv = ConversationRow(id=f"cnv_{uuid.uuid4().hex[:8]}", timeline_id=tl.id, location_id=c.current_location, participants_json=[c.id, "observer"], topic="Observer dialogue", tone=reply_tone, started_sim_time=tl.sim_time_min, is_observer_chat=True, source_mode=source)
            sess.add(cnv)
            sess.flush()
            sess.add_all([
                ConversationMessageRow(conversation_id=cnv.id, speaker_id="observer", speaker_name="Observer", content=message[:320], tone="neutral", sim_time_min=tl.sim_time_min),
                ConversationMessageRow(conversation_id=cnv.id, speaker_id=c.id, speaker_name=c.name, content=reply_text, tone=reply_tone, sim_time_min=tl.sim_time_min),
            ])
            c.speech_bubble, c.speech_expires_sim_min = reply_text[:110], tl.sim_time_min + 16.0
            ev = emit_event(sess, tl, event_type="OBSERVER_CONVERSATION", category="conversation", title=f"Observer spoke with {c_name}", details=f"You: \"{message[:90]}\" — {c_name}: \"{reply_text[:120]}\"", source_entity_id=c.id, participants=[c.id], source_mode=source, importance=7)
            record_memory(sess, timeline_id=tl.id, character_id=c.id, sim_time_min=tl.sim_time_min, event_type="conversation", summary=f"The Observer asked: '{message[:90]}' and I answered about {c_goal[:60]}.", source_event_id=ev.id, importance=7, emotional_significance=0.35, related_location_id=c.current_location)
            return {"conversation_id": cnv.id, "character_id": c.id, "reply": reply_text, "tone": reply_tone, "source": source}

    # ---------- Feature 24: Reproducible Experiment Runner ----------

    def run_experiment(self, sess: Session, experiment_id: str) -> dict:
        exp = sess.get(ExperimentRow, experiment_id)
        if not exp:
            raise ValueError("Experiment not found")
        snap = sess.get(WorldSnapshotRow, exp.base_snapshot_id) if exp.base_snapshot_id else sess.query(WorldSnapshotRow).filter_by(world_id=exp.base_world_id).order_by(WorldSnapshotRow.created_at.desc()).first()
        if not snap:
            raise ValueError("No base snapshot available for experiment")

        exp.status = "running"
        results = []
        for idx in range(max(1, min(4, exp.num_runs))):
            run_seed = 1000 + idx * 37
            tl = branch_from_snapshot(sess, snap, new_name=f"{exp.name} — Run #{idx+1}", seed_override=run_seed, notes=exp.hypothesis)
            run = ExperimentRunRow(id=f"run_{uuid.uuid4().hex[:8]}", experiment_id=exp.id, timeline_id=tl.id, run_index=idx + 1, seed=run_seed, assigned_vars_json=exp.config_json, status="running")
            sess.add(run)
            sess.flush()

            # Apply optional variable override (e.g. weather="drought" or food_delta)
            if exp.config_json.get("weather"):
                tl.weather = str(exp.config_json["weather"])
            if exp.config_json.get("food_delta"):
                adjust_world_resource(sess, tl.id, "food", float(exp.config_json["food_delta"]))

            steps = max(2, min(120, int(exp.duration_sim_minutes // 15)))
            for _ in range(steps):
                self.step_timeline(sess, tl, 15.0, allow_ai=False)

            invs = {i.resource_key: i.quantity for i in sess.query(InventoryRow).filter_by(timeline_id=tl.id, owner_type="world").all()}
            rels = sess.query(CharacterRelationshipRow).filter_by(timeline_id=tl.id).all()
            avg_trust = round(sum(r.trust for r in rels) / len(rels), 2) if rels else 0.0
            ev_cnt = sess.query(WorldEventRow).filter_by(timeline_id=tl.id).count()
            metrics = [("food_final", invs.get("food", 0.0)), ("currency_final", invs.get("currency", 0.0)), ("avg_trust", avg_trust), ("events_total", float(ev_cnt))]
            for mk, mv in metrics:
                sess.add(ExperimentMetricRow(run_id=run.id, metric_key=mk, metric_value=mv, recorded_sim_time=tl.sim_time_min))
            run.status = "completed"
            run.completed_at = time.time()
            results.append({"run_id": run.id, "timeline_id": tl.id, "seed": run_seed, "metrics": dict(metrics)})

        exp.status = "completed"
        sess.flush()
        return {"experiment_id": exp.id, "status": exp.status, "runs": results}

    # ---------- Read Snapshot Serializer ----------

    def serialize_snapshot(self, sess: Session, timeline_id: str) -> dict:
        tl = sess.get(TimelineRow, timeline_id)
        if not tl:
            raise ValueError("Timeline not found")
        day, mod, label = format_sim_time(tl.sim_time_min)
        chars = sess.query(CharacterRow).filter_by(timeline_id=tl.id).order_by(CharacterRow.char_key).all()
        invs = sess.query(InventoryRow).filter_by(timeline_id=tl.id, owner_type="world").order_by(InventoryRow.resource_key).all()
        blds = sess.query(BuildingRow).filter_by(timeline_id=tl.id).all()
        projects = sess.query(CharacterRow).filter_by(timeline_id=tl.id).count()  # unused guard
        _ = projects

        res_chars = []
        for c in chars:
            n = sess.get(CharacterNeedRow, c.id)
            e = sess.get(CharacterEmotionRow, c.id)
            t = sess.get(CharacterTraitRow, c.id)
            goals = sess.query(CharacterGoalRow).filter_by(character_id=c.id, status="active").all()
            short_g = next((g.description for g in goals if g.horizon == "short"), "")
            long_g = next((g.description for g in goals if g.horizon == "long"), "")
            res_chars.append({
                "id": c.id,
                "char_key": c.char_key,
                "name": c.name,
                "profession": c.profession,
                "bio": c.bio,
                "home_location": c.home_location,
                "work_location": c.work_location,
                "current_location": c.current_location,
                "position": {"x": c.pos_x, "y": c.pos_y, "z": c.pos_z},
                "facing_angle": c.facing_angle,
                "is_moving": c.is_moving,
                "is_alive": c.is_alive,
                "age_years": round(c.age_days / 365.0, 1),
                "life_stage": c.life_stage,
                "currency": c.currency,
                "current_activity": c.current_activity,
                "activity_label": c.activity_label,
                "intent_summary": c.intent_summary,
                "last_decision_source": c.last_decision_source,
                "speech_bubble": c.speech_bubble,
                "appearance": c.appearance_json,
                "mood": e.dominant_mood if e else "content",
                "short_term_goal": short_g,
                "long_term_goal": long_g,
                "needs": {"hunger": n.hunger, "energy": n.energy, "social": n.social, "shelter": n.shelter, "purpose": n.purpose} if n else {},
                "emotions": {
                    "happiness": e.happiness, "sadness": e.sadness, "frustration": e.frustration,
                    "fear": e.fear, "excitement": e.excitement, "curiosity": e.curiosity_state,
                    "belonging": e.belonging, "achievement": e.achievement, "security": e.security,
                    "autonomy": e.autonomy, "dominant_mood": e.dominant_mood,
                } if e else {},
                "traits": {
                    "curiosity": t.curiosity, "sociability": t.sociability, "empathy": t.empathy,
                    "conscientiousness": t.conscientiousness, "independence": t.independence,
                    "risk_tolerance": t.risk_tolerance, "honesty": t.honesty, "ambition": t.ambition,
                } if t else {},
            })

        return {
            "world_id": tl.world_id,
            "timeline_id": tl.id,
            "timeline_name": tl.name,
            "status": tl.status,
            "speed": tl.speed,
            "sim_tick": tl.sim_tick,
            "sim_time": round(tl.sim_time_min, 2),
            "day": day,
            "minute_of_day": round(mod, 2),
            "time_label": label,
            "season": tl.season,
            "weather": tl.weather,
            "temperature_c": tl.temperature_c,
            "wind_kph": tl.wind_kph,
            "crop_modifier": crop_yield_modifier(tl.season, tl.weather),
            "ai_queue_depth": self.ai_queue.depth,
            "ai_active_requests": self.ai_queue.active,
            "tick_latency_ms": self._last_tick_ms,
            "resources": [
                {"key": i.resource_key, "quantity": i.quantity, "max_capacity": i.max_capacity, "market_price": i.market_price}
                for i in invs
            ],
            "buildings": [
                {"id": b.id, "type": b.building_type, "name": b.name, "pos_x": b.pos_x, "pos_z": b.pos_z, "location_id": b.location_id}
                for b in blds
            ],
            "residents": res_chars,
        }
