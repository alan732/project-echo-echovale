"""Features 29 & 40: Structured Negotiations, Agreements, Mediation, Treaties & War Escalation."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.database.expansion_models import AgreementRow, DiplomaticTreatyRow, NegotiationRecordRow
from app.database.models import DiplomacyRow
from app.social.service import update_relationship


def create_agreement(
    sess: Session,
    timeline_id: str,
    *,
    agreement_type: str,
    party_a_type: str,
    party_a_id: str,
    party_b_type: str,
    party_b_id: str,
    title: str,
    terms: dict,
    duration_min: float = 2880.0,
    sim_time_min: float = 0.0,
    mediator_id: str | None = None,
) -> AgreementRow:
    ag = AgreementRow(
        id=f"agr_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id,
        agreement_type=agreement_type, party_a_type=party_a_type, party_a_id=party_a_id,
        party_b_type=party_b_type, party_b_id=party_b_id, title=title[:140],
        terms_json=terms, status="active",
        expires_sim_time=sim_time_min + duration_min, created_sim_time=sim_time_min,
    )
    sess.add(ag)
    sess.flush()
    sess.add(NegotiationRecordRow(
        timeline_id=timeline_id, agreement_id=ag.id, mediator_id=mediator_id,
        summary=f"Signed {agreement_type} agreement: {title}",
        outcome="mediated" if mediator_id else "agreed", sim_time_min=sim_time_min,
    ))
    if party_a_type == "character" and party_b_type == "character":
        update_relationship(sess, timeline_id, party_a_id, party_b_id, sim_time_min, f"Signed agreement: {title}", trust_d=4.5, respect_d=3.5, affinity_d=3.0)
    sess.flush()
    return ag


def break_agreement(sess: Session, agreement_id: str, breaker_id: str, sim_time_min: float) -> AgreementRow:
    ag = sess.get(AgreementRow, agreement_id)
    if not ag:
        raise ValueError("Agreement not found")
    ag.status = "broken"
    sess.add(NegotiationRecordRow(
        timeline_id=ag.timeline_id, agreement_id=ag.id,
        summary=f"{breaker_id} breached agreement '{ag.title}'", outcome="collapsed", sim_time_min=sim_time_min,
    ))
    if ag.party_a_type == "character" and ag.party_b_type == "character":
        other = ag.party_b_id if breaker_id == ag.party_a_id else ag.party_a_id
        update_relationship(sess, ag.timeline_id, other, breaker_id, sim_time_min, f"Breached agreement: {ag.title}", trust_d=-18.0, affinity_d=-14.0, respect_d=-12.0, suspicion_d=22.0)
    sess.flush()
    return ag


def sign_treaty(
    sess: Session, timeline_id: str, civ_a_id: str, civ_b_id: str,
    treaty_type: str, terms: dict, sim_time_min: float,
) -> DiplomaticTreatyRow:
    tr = DiplomaticTreatyRow(
        id=f"trt_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id,
        civ_a_id=civ_a_id, civ_b_id=civ_b_id, treaty_type=treaty_type,
        terms_json=terms, status="active", signed_sim_time=sim_time_min,
    )
    sess.add(tr)
    dip = sess.query(DiplomacyRow).filter_by(timeline_id=timeline_id).first()
    if dip:
        if treaty_type in ("peace_treaty", "ceasefire"):
            dip.stance = "neutral"
            dip.trust = round(min(100.0, dip.trust + 12.0), 1)
            dip.last_event_summary = f"Signed {treaty_type.replace('_', ' ')} halting active hostilities."
        elif treaty_type == "alliance":
            dip.stance = "allied"
            dip.trust = round(min(100.0, dip.trust + 18.0), 1)
            dip.trade_agreement = True
            dip.knowledge_exchange = True
        elif treaty_type == "sanctions":
            dip.stance = "tense"
            dip.trade_agreement = False
            dip.trust = round(max(0.0, dip.trust - 16.0), 1)
    sess.flush()
    return tr
