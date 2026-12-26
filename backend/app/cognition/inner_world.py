"""Feature 01: Inner world & emotional state dynamics driven by real events and needs."""
from __future__ import annotations

from sqlalchemy.orm import Session
from app.database.models import CharacterEmotionRow, CharacterNeedRow, CharacterSecretRow, CharacterTraitRow


def _clamp(v: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return round(max(lo, min(hi, v)), 1)


def update_emotions(
    em: CharacterEmotionRow,
    needs: CharacterNeedRow,
    traits: CharacterTraitRow,
    *,
    weather: str,
    indoor: bool,
    food_low: bool,
    hours_dt: float,
) -> None:
    """Evolve emotional states gradually based on actual physiological, environmental & social state."""
    rate = min(1.0, hours_dt * 1.4)
    # Happiness rises when well-fed, rested, connected
    target_happy = (100 - needs.hunger) * 0.35 + needs.energy * 0.25 + needs.social * 0.25 + needs.shelter * 0.15
    em.happiness = _clamp(em.happiness + (target_happy - em.happiness) * rate * 0.35)

    # Frustration increases when hungry/exhausted or blocked during shortage
    target_frust = max(0.0, needs.hunger - 45) * 0.8 + max(0.0, 40 - needs.energy) * 0.9 + (18 if food_low else 0)
    em.frustration = _clamp(em.frustration + (target_frust - em.frustration) * rate * 0.35)

    # Sadness tracks low social belonging
    target_sad = max(0.0, 50 - needs.social) * 1.1 + max(0.0, 40 - em.belonging) * 0.6
    em.sadness = _clamp(em.sadness + (target_sad - em.sadness) * rate * 0.25)

    # Fear & security react to severe weather exposure & risk tolerance
    storm_stress = 28.0 if (weather == "storm" and not indoor) else (12.0 if weather in ("rain", "drought") else 0.0)
    target_fear = storm_stress * (1.2 - traits.risk_tolerance * 0.6) + (18.0 if food_low else 0.0)
    em.fear = _clamp(em.fear + (target_fear - em.fear) * rate * 0.4)
    em.security = _clamp(100.0 - em.fear * 0.8 - (14.0 if food_low else 0.0) + (8.0 if indoor else 0.0))

    em.belonging = _clamp(em.belonging + (needs.social - em.belonging) * rate * 0.3)
    em.curiosity_state = _clamp(em.curiosity_state + (traits.curiosity * 88.0 - em.curiosity_state) * rate * 0.18)
    em.autonomy = _clamp(em.autonomy + (traits.independence * 86.0 - em.autonomy) * rate * 0.18)
    em.excitement = _clamp(max(8.0, em.excitement - 2.0 * hours_dt))
    em.achievement = _clamp(max(12.0, em.achievement - 0.6 * hours_dt))

    # Dominant mood label
    if em.fear >= 52:
        em.dominant_mood = "anxious"
    elif em.frustration >= 54:
        em.dominant_mood = "frustrated"
    elif em.sadness >= 50:
        em.dominant_mood = "lonely"
    elif em.excitement >= 62:
        em.dominant_mood = "excited"
    elif em.happiness >= 72:
        em.dominant_mood = "joyful"
    elif em.curiosity_state >= 72:
        em.dominant_mood = "curious"
    elif needs.energy < 25:
        em.dominant_mood = "weary"
    else:
        em.dominant_mood = "content"


def get_visible_secrets(sess: Session, timeline_id: str, viewer_character_id: str | None) -> list[CharacterSecretRow]:
    """Feature 04: Enforce strict visibility — characters only see secrets explicitly shared with them."""
    secrets = sess.query(CharacterSecretRow).filter_by(timeline_id=timeline_id).all()
    if viewer_character_id is None:
        return secrets  # Observer / God Mode view
    return [s for s in secrets if s.disclosed or viewer_character_id in (s.known_by_json or [])]


def disclose_secret(sess: Session, secret: CharacterSecretRow, recipient_id: str) -> bool:
    known = list(secret.known_by_json or [])
    if recipient_id not in known:
        known.append(recipient_id)
        secret.known_by_json = known
        sess.flush()
        return True
    return False
