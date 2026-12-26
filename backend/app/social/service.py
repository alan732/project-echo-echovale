"""Features 02, 05, 10 & 18: Relationships, Rumor/Gossip Network, Emergent Language & Culture."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.core.rng import DeterministicRNG
from app.database.models import (
    CharacterKnowledgeRow, CharacterRelationshipRow, CharacterRow, CharacterTraitRow,
    LanguageTermRow, LanguageUsageRow, RumorRow, RumorTransmissionRow, RumorVersionRow,
    TraditionRow,
)


def _clamp(v: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return round(max(lo, min(hi, v)), 2)


def classify_bond(r: CharacterRelationshipRow) -> str:
    if r.suspicion >= 48 or (r.affinity < 38 and r.trust < 42):
        return "rival"
    avg = 0.30 * r.trust + 0.25 * r.affinity + 0.20 * r.familiarity + 0.25 * r.respect
    if avg >= 78 and r.gratitude >= 42:
        return "close_friend"
    if avg >= 68:
        return "ally"
    if avg >= 56:
        return "friend"
    return "acquaintance"


def update_relationship(
    sess: Session,
    timeline_id: str,
    a_id: str,
    b_id: str,
    sim_time_min: float,
    summary: str,
    *,
    trust_d: float = 0.0,
    affinity_d: float = 0.0,
    familiarity_d: float = 0.0,
    respect_d: float = 0.0,
    suspicion_d: float = 0.0,
    gratitude_d: float = 0.0,
) -> tuple[CharacterRelationshipRow, CharacterRelationshipRow]:
    day = int(sim_time_min // 1440) + 1
    impact = round((trust_d + affinity_d + respect_d - suspicion_d) / 14.0, 2)
    exp = {"sim_time": round(sim_time_min, 1), "day": day, "summary": summary[:160], "impact": impact}

    def _apply(fid: str, tid: str, factor: float) -> CharacterRelationshipRow:
        rel = sess.query(CharacterRelationshipRow).filter_by(timeline_id=timeline_id, from_character_id=fid, to_character_id=tid).first()
        if not rel:
            rel = CharacterRelationshipRow(timeline_id=timeline_id, from_character_id=fid, to_character_id=tid)
            sess.add(rel)
            sess.flush()
        rel.trust = _clamp(rel.trust + trust_d * factor)
        rel.affinity = _clamp(rel.affinity + affinity_d * factor)
        rel.familiarity = _clamp(rel.familiarity + familiarity_d)
        rel.respect = _clamp(rel.respect + respect_d * factor)
        rel.suspicion = _clamp(rel.suspicion + suspicion_d * factor)
        rel.gratitude = _clamp(rel.gratitude + gratitude_d * factor)
        rel.shared_experiences_count += 1
        rel.recent_experiences_json = [exp] + list(rel.recent_experiences_json or [])[:7]
        rel.last_interaction_sim_time = sim_time_min
        rel.label = classify_bond(rel)
        return rel

    r_ab = _apply(a_id, b_id, 1.0)
    r_ba = _apply(b_id, a_id, 0.9)
    sess.flush()
    return r_ab, r_ba


def transmit_rumor(
    sess: Session,
    timeline_id: str,
    sender: CharacterRow,
    receiver: CharacterRow,
    sim_time_min: float,
    rng: DeterministicRNG,
    allow_distortion: bool = True,
) -> dict | None:
    """Propagate an active rumor with trust checks, withholding, and optional distortion."""
    rumors = sess.query(RumorRow).filter_by(timeline_id=timeline_id).order_by(RumorRow.created_sim_time.desc()).limit(10).all()
    if not rumors:
        return None
    rumor = rng.choice(rumors)
    rel = sess.query(CharacterRelationshipRow).filter_by(timeline_id=timeline_id, from_character_id=receiver.id, to_character_id=sender.id).first()
    s_traits = sess.get(CharacterTraitRow, sender.id)
    source_trust = round((rel.trust if rel else 50.0) / 100.0, 2)

    # Sender may withhold if suspicious or high honesty regarding uncertain claim
    withheld = (rel is not None and rel.suspicion > 52) or (s_traits is not None and s_traits.honesty > 0.88 and rumor.truth_value < 0.4)
    latest_ver = sess.query(RumorVersionRow).filter_by(rumor_id=rumor.id).order_by(RumorVersionRow.version_num.desc()).first()
    if not latest_ver:
        return None

    used_ver = latest_ver
    distorted = False
    if not withheld and allow_distortion and s_traits and s_traits.honesty < 0.72 and rng.random() < 0.35:
        exaggerations = [
            " (some say it may happen far sooner)",
            " — word is the council is worried",
            " (though details shift with each telling)",
        ]
        new_text = (latest_ver.claim_text.split(" (")[0] + rng.choice(exaggerations))[:260]
        used_ver = RumorVersionRow(
            rumor_id=rumor.id, version_num=latest_ver.version_num + 1,
            claim_text=new_text, distortion_level=min(1.0, round(latest_ver.distortion_level + 0.25, 2)),
            created_by_id=sender.id,
        )
        sess.add(used_ver)
        sess.flush()
        distorted = True

    accepted = (not withheld) and (source_trust >= 0.38)
    sess.add(RumorTransmissionRow(
        rumor_id=rumor.id, version_id=used_ver.id, from_character_id=sender.id, to_character_id=receiver.id,
        accepted=accepted, withheld=withheld, source_trust=source_trust, sim_time_min=sim_time_min,
    ))
    if not withheld:
        rumor.spread_count += 1
        if accepted:
            known = sess.query(CharacterKnowledgeRow).filter_by(character_id=receiver.id, knowledge_key=f"rumor:{rumor.id}").first()
            if not known:
                sess.add(CharacterKnowledgeRow(
                    timeline_id=timeline_id, character_id=receiver.id, knowledge_key=f"rumor:{rumor.id}",
                    category="rumor", confidence=round(source_trust * rumor.truth_value, 2),
                    learned_from_id=sender.id, learned_sim_time=sim_time_min,
                ))
    sess.flush()
    return {
        "rumor_id": rumor.id, "claim": used_ver.claim_text, "withheld": withheld,
        "accepted": accepted, "distorted": distorted, "source_trust": source_trust,
    }


def adopt_or_coin_language_term(
    sess: Session, timeline_id: str, speaker: CharacterRow, listener: CharacterRow, sim_time_min: float, rng: DeterministicRNG
) -> LanguageTermRow | None:
    terms = sess.query(LanguageTermRow).filter_by(timeline_id=timeline_id).all()
    if terms and rng.random() < 0.72:
        t = rng.choice(terms)
        t.adoption_count += 1
        sess.add(LanguageUsageRow(term_id=t.id, character_id=speaker.id, used_sim_time=sim_time_min))
        sess.add(LanguageUsageRow(term_id=t.id, character_id=listener.id, used_sim_time=sim_time_min))
        sess.flush()
        return t
    pool = [
        ("Bellmark", "Moment the Clock Hall shadow crosses the fountain", "location"),
        ("Clear-cask", "Surplus water or broth stored before dry weather", "object"),
        ("Brookwatch", "Evening walk along the stone bridge to read the wind", "cultural"),
        ("Fair-hand", "Reliable helper who keeps promises without delay", "nickname"),
        ("Warm-anvil", "Friendly greeting shared between workshop artisans", "greeting"),
    ]
    existing_names = {t.term for t in terms}
    choices = [p for p in pool if p[0] not in existing_names]
    if not choices:
        return None
    term_str, meaning, cat = rng.choice(choices)
    row = LanguageTermRow(
        timeline_id=timeline_id, term=term_str, meaning=meaning, category=cat,
        origin_character_id=speaker.id, adoption_count=2, created_sim_time=sim_time_min,
    )
    sess.add(row)
    sess.flush()
    return row


def observe_tradition(sess: Session, timeline_id: str, tradition_name: str, desc: str, civ_id: str | None, sim_time_min: float) -> TraditionRow:
    existing = sess.query(TraditionRow).filter_by(timeline_id=timeline_id, name=tradition_name).first()
    if existing:
        existing.times_observed += 1
        existing.adoption_rate = min(1.0, round(existing.adoption_rate + 0.05, 2))
        sess.flush()
        return existing
    tr = TraditionRow(
        id=f"trd_{uuid.uuid4().hex[:8]}", timeline_id=timeline_id, civilization_id=civ_id,
        name=tradition_name, category="festival", description=desc,
        origin_summary="Emerged from repeated shared gatherings in Echovale.",
        adoption_rate=0.55, times_observed=1, created_sim_time=sim_time_min,
    )
    sess.add(tr)
    sess.flush()
    return tr
