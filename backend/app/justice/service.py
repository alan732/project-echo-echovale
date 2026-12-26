"""Features 42, 43 & 44: Crime & Justice, Community Reputation, Revenge, Forgiveness & Reconciliation."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.conflict.emotions import trigger_emotion
from app.database.expansion_models import (
    CrimeRecordRow, InvestigationRow, JusticeCaseRow, ReconciliationEventRow, ReputationRecordRow,
)
from app.database.models import CharacterRow, CharacterTraitRow
from app.perception.service import record_observation
from app.social.service import update_relationship


def ensure_reputation(sess: Session, timeline_id: str) -> None:
    chars = sess.query(CharacterRow).filter_by(timeline_id=timeline_id).all()
    for c in chars:
        exists = sess.query(ReputationRecordRow).filter_by(timeline_id=timeline_id, subject_id=c.id, community_id="echovale").first()
        if not exists:
            sess.add(ReputationRecordRow(
                timeline_id=timeline_id, subject_id=c.id, community_id="echovale",
                trustworthiness=68.0, popularity=62.0, leadership_rep=54.0, social_influence=48.0, reliability=68.0,
            ))
    sess.flush()


def record_crime_and_investigate(
    sess: Session,
    timeline_id: str,
    *,
    offense_type: str,
    perpetrator_id: str,
    victim_id: str | None,
    investigator: CharacterRow,
    summary: str,
    evidence: list[str],
    sim_time_min: float,
) -> tuple[CrimeRecordRow, InvestigationRow, JusticeCaseRow]:
    """Perpetrator stays hidden in crime_records; investigators build evidence via Perception system!"""
    crime = CrimeRecordRow(
        id=f"crm_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id,
        offense_type=offense_type, actual_perpetrator_id=perpetrator_id, victim_id=victim_id,
        summary=summary[:260], evidence_json=evidence, reported=True, sim_time_min=sim_time_min,
    )
    sess.add(crime)
    sess.flush()

    # Investigator observes evidence (never omniscient database peeking!)
    record_observation(
        sess, timeline_id=timeline_id, observer=investigator,
        raw_fact=f"Evidence found in {offense_type} case: {', '.join(evidence)}",
        topic_key=f"crime:{crime.id}", mode="witnessed", sim_time_min=sim_time_min,
    )
    inv = InvestigationRow(
        id=f"inv_{uuid.uuid4().hex[:8]}", crime_id=crime.id,
        investigator_id=investigator.id, suspects_json=[perpetrator_id] if evidence else [],
        evidence_found_json=evidence, confidence=min(0.95, 0.35 + len(evidence) * 0.2), status="open",
    )
    sess.add(inv)
    case = JusticeCaseRow(
        id=f"cas_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id,
        crime_id=crime.id, accused_id=perpetrator_id if evidence else "",
        verdict="pending",
    )
    sess.add(case)
    sess.flush()
    return crime, inv, case


def resolve_justice_case(sess: Session, case_id: str, verdict: str, penalty: str, sim_time_min: float) -> JusticeCaseRow:
    case = sess.get(JusticeCaseRow, case_id)
    if not case:
        raise ValueError("Case not found")
    case.verdict = verdict
    case.penalty = penalty
    case.decided_sim_time = sim_time_min
    ensure_reputation(sess, case.timeline_id)
    if verdict == "guilty" and case.accused_id:
        rep = sess.query(ReputationRecordRow).filter_by(timeline_id=case.timeline_id, subject_id=case.accused_id, community_id="echovale").first()
        if rep:
            rep.trustworthiness = round(max(5.0, rep.trustworthiness - 22.0), 1)
            rep.popularity = round(max(5.0, rep.popularity - 16.0), 1)
            rep.controversies_json = list(rep.controversies_json or []) + [f"Convicted: {penalty}"]
        trigger_emotion(sess, timeline_id=case.timeline_id, character_id=case.accused_id, emotion="shame", delta=22.0, cause=f"Tribunal verdict: {penalty}", sim_time_min=sim_time_min)
    sess.flush()
    return case


def attempt_reconciliation(
    sess: Session, timeline_id: str, actor: CharacterRow, target: CharacterRow,
    action_kind: str, summary: str, sim_time_min: float,
) -> ReconciliationEventRow:
    """Feature 44: Forgiveness is NOT automatic; revenge is NOT mandatory — personality shapes outcome."""
    t_traits = sess.get(CharacterTraitRow, target.id)
    outcome = "recorded"
    if action_kind == "apology":
        if t_traits and (t_traits.empathy >= 0.55 or t_traits.honesty >= 0.72):
            outcome = "forgiven"
            update_relationship(sess, timeline_id, actor.id, target.id, sim_time_min, f"Accepted apology: {summary}", trust_d=12.0, affinity_d=14.0, suspicion_d=-12.0, gratitude_d=8.0)
            trigger_emotion(sess, timeline_id=timeline_id, character_id=target.id, emotion="resentment", delta=-18.0, cause=f"Accepted apology from {actor.name}", sim_time_min=sim_time_min)
        else:
            outcome = "rejected"
            trigger_emotion(sess, timeline_id=timeline_id, character_id=actor.id, emotion="guilt", delta=10.0, cause=f"Apology rejected by {target.name}", sim_time_min=sim_time_min)
    elif action_kind == "revenge":
        outcome = "escalated"
        update_relationship(sess, timeline_id, actor.id, target.id, sim_time_min, f"Retaliation: {summary}", trust_d=-16.0, affinity_d=-18.0, suspicion_d=20.0)
        trigger_emotion(sess, timeline_id=timeline_id, character_id=target.id, emotion="hatred", delta=16.0, cause=f"Retaliation from {actor.name}", sim_time_min=sim_time_min)
    else:
        update_relationship(sess, timeline_id, actor.id, target.id, sim_time_min, summary, trust_d=5.0, affinity_d=6.0)

    ev = ReconciliationEventRow(
        timeline_id=timeline_id, actor_id=actor.id, target_id=target.id,
        action_kind=action_kind, summary=summary[:220], outcome=outcome, sim_time_min=sim_time_min,
    )
    sess.add(ev)
    sess.flush()
    return ev
