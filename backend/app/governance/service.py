"""Feature 28: Governance, Councils, Proposals, Voting, Laws & Public Approval."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.database.expansion_models import GovernanceProfileRow, GovernanceProposalRow, LawRow, VoteRow
from app.database.models import CharacterRow, CharacterTraitRow, CivilizationRow


def ensure_governance(sess: Session, timeline_id: str) -> None:
    civs = sess.query(CivilizationRow).filter_by(timeline_id=timeline_id).all()
    chars = sess.query(CharacterRow).filter_by(timeline_id=timeline_id, is_alive=True).all()
    for civ in civs:
        if sess.get(GovernanceProfileRow, civ.id):
            continue
        is_echo = civ.civ_key == "echovale"
        leader = next((c.id for c in chars if c.profession == "Researcher"), chars[0].id if chars else None) if is_echo else None
        council = [c.id for c in chars[:4]] if is_echo else []
        sess.add(GovernanceProfileRow(
            civilization_id=civ.id, timeline_id=timeline_id,
            system_type="council" if is_echo else "guild_assembly",
            leader_character_id=leader, council_members_json=council,
            public_approval=72.0 if is_echo else 65.0, stability=76.0,
        ))
        if is_echo and not sess.query(LawRow).filter_by(civilization_id=civ.id).first():
            sess.add(LawRow(
                id=f"law_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id, civilization_id=civ.id,
                title="Commons Pantry Reserve", rule_key="food_reserve_20",
                description="Keep at least 20 crates of food stored for seasonal emergencies.",
                active=True, compliance_rate=0.88,
            ))
    sess.flush()


def create_proposal(
    sess: Session, timeline_id: str, civ_id: str, proposer_id: str | None,
    title: str, description: str, proposal_type: str = "law", sim_time_min: float = 0.0,
) -> GovernanceProposalRow:
    prop = GovernanceProposalRow(
        id=f"prp_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id, civilization_id=civ_id,
        proposer_id=proposer_id, proposal_type=proposal_type,
        title=title[:140], description=description[:400], status="open", created_sim_time=sim_time_min,
    )
    sess.add(prop)
    sess.flush()
    return prop


def vote_and_resolve_proposal(sess: Session, proposal_id: str, sim_time_min: float) -> GovernanceProposalRow:
    """Have council/residents vote deterministically from personality traits & enact or reject."""
    prop = sess.get(GovernanceProposalRow, proposal_id)
    if not prop or prop.status != "open":
        raise ValueError("Proposal not found or already closed")
    gov = sess.get(GovernanceProfileRow, prop.civilization_id)
    voters = sess.query(CharacterRow).filter_by(timeline_id=prop.timeline_id, is_alive=True).all()
    for v in voters:
        if sess.query(VoteRow).filter_by(proposal_id=prop.id, voter_id=v.id).first():
            continue
        t = sess.get(CharacterTraitRow, v.id)
        if prop.proposal_type == "ration":
            choice = "for" if (t and (t.conscientiousness + t.empathy) > 1.25) else "against"
        elif prop.proposal_type == "tax":
            choice = "against" if (t and t.independence > 0.72) else "for"
        else:
            choice = "for" if (t and t.conscientiousness >= 0.55) else "against"
        sess.add(VoteRow(proposal_id=prop.id, voter_id=v.id, choice=choice, rationale=f"Guided by {v.profession} priorities"))
        if choice == "for":
            prop.votes_for += 1
        else:
            prop.votes_against += 1

    if prop.votes_for >= prop.votes_against:
        prop.status = "enacted"
        if prop.proposal_type in ("law", "ration", "tax"):
            sess.add(LawRow(
                id=f"law_{uuid.uuid4().hex[:8]}", timeline_id=prop.timeline_id,
                civilization_id=prop.civilization_id, title=prop.title,
                rule_key=prop.proposal_type, description=prop.description,
                active=True, compliance_rate=round(min(0.96, 0.55 + (prop.votes_for / max(1, prop.votes_for + prop.votes_against)) * 0.4), 2),
                enacted_sim_time=sim_time_min,
            ))
        if gov:
            gov.public_approval = round(min(100.0, gov.public_approval + 2.5), 1)
    else:
        prop.status = "rejected"
        if gov:
            gov.public_approval = round(max(15.0, gov.public_approval - 2.0), 1)
    sess.flush()
    return prop
