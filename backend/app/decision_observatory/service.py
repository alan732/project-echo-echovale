"""Feature 34: Decision Observatory — structured explainable decision logs (NO hidden chain-of-thought)."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.database.expansion_models import DecisionRecordRow


def log_decision(
    sess: Session,
    *,
    timeline_id: str,
    character_id: str,
    sim_time_min: float,
    character_state: dict,
    observations: list[str],
    memories: list[str],
    active_goals: list[str],
    available_actions: list[str],
    selected_action: str,
    rationale_summary: str,
    validation_passed: bool = True,
    outcome_summary: str = "",
    source_mode: str = "deterministic",
) -> DecisionRecordRow:
    rec = DecisionRecordRow(
        id=f"dec_{uuid.uuid4().hex[:10]}",
        timeline_id=timeline_id, character_id=character_id, sim_time_min=sim_time_min,
        character_state_json=character_state, observations_json=observations[:6],
        memories_json=memories[:5], active_goals_json=active_goals[:4],
        available_actions_json=available_actions[:12], selected_action=selected_action,
        rationale_summary=rationale_summary[:240], validation_passed=validation_passed,
        outcome_summary=outcome_summary[:200], source_mode=source_mode,
    )
    sess.add(rec)
    sess.flush()
    return rec
