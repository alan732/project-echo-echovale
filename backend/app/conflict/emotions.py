"""Feature 36: Advanced 20-Emotion Depth System with recorded causes, triggers & regulation."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.database.expansion_models import EmotionalHistoryRow, EmotionalTriggerRow
from app.database.models import CharacterRow

EMOTIONS_LIST = (
    "anger", "fear", "happiness", "sadness", "jealousy", "pride", "shame", "guilt",
    "gratitude", "affection", "hatred", "loyalty", "resentment", "grief",
    "excitement", "hope", "despair", "suspicion", "courage", "frustration",
)

BASELINE: dict[str, float] = {
    "anger": 5.0, "fear": 6.0, "happiness": 62.0, "sadness": 8.0, "jealousy": 4.0,
    "pride": 34.0, "shame": 4.0, "guilt": 4.0, "gratitude": 30.0, "affection": 34.0,
    "hatred": 2.0, "loyalty": 58.0, "resentment": 5.0, "grief": 0.0,
    "excitement": 28.0, "hope": 60.0, "despair": 4.0, "suspicion": 10.0,
    "courage": 54.0, "frustration": 8.0,
}


def ensure_emotions_20(sess: Session, timeline_id: str) -> None:
    chars = sess.query(CharacterRow).filter_by(timeline_id=timeline_id).all()
    for c in chars:
        if not sess.get(EmotionalHistoryRow, c.id):
            sess.add(EmotionalHistoryRow(character_id=c.id, timeline_id=timeline_id))
    sess.flush()


def trigger_emotion(
    sess: Session,
    *,
    timeline_id: str,
    character_id: str,
    emotion: str,
    delta: float,
    cause: str,
    sim_time_min: float,
    source_event_id: str | None = None,
) -> EmotionalHistoryRow:
    """Apply a cause-recorded emotional shift (never random sliders!)."""
    if emotion not in EMOTIONS_LIST:
        raise ValueError(f"Unknown emotion: {emotion}")
    eh = sess.get(EmotionalHistoryRow, character_id)
    if not eh:
        eh = EmotionalHistoryRow(character_id=character_id, timeline_id=timeline_id)
        sess.add(eh)
        sess.flush()
    cur = float(getattr(eh, emotion))
    setattr(eh, emotion, round(max(0.0, min(100.0, cur + delta)), 1))
    eh.sim_time_min = sim_time_min
    sess.add(EmotionalTriggerRow(
        timeline_id=timeline_id, character_id=character_id,
        emotion=emotion, delta=round(delta, 1), cause=cause[:220],
        source_event_id=source_event_id, sim_time_min=sim_time_min,
    ))
    sess.flush()
    return eh


def regulate_emotions(sess: Session, timeline_id: str, hours_elapsed: float, sim_time_min: float) -> None:
    """Natural emotional recovery toward baseline (grief & resentment fade much slower than anger/excitement)."""
    ensure_emotions_20(sess, timeline_id)
    rows = sess.query(EmotionalHistoryRow).filter_by(timeline_id=timeline_id).all()
    for eh in rows:
        for em in EMOTIONS_LIST:
            base = BASELINE[em]
            cur = float(getattr(eh, em))
            rate = 0.008 if em in ("grief", "resentment", "hatred", "loyalty") else 0.035
            nxt = cur + (base - cur) * min(0.5, rate * hours_elapsed)
            setattr(eh, em, round(nxt, 1))
        eh.sim_time_min = sim_time_min
    sess.flush()


def serialize_emotions_20(eh: EmotionalHistoryRow | None) -> dict[str, float]:
    if not eh:
        return dict(BASELINE)
    return {em: float(getattr(eh, em)) for em in EMOTIONS_LIST}
