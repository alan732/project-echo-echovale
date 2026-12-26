"""Feature 33: Echo World Workshop — reusable versioned world templates & world generator."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from app.database.expansion_models import WorldTemplateRow
from app.database.models import InventoryRow, WorldRuleRow
from app.simulation.seed_data import seed_fresh_universe
from app.simulation.snapshots import create_snapshot


DEFAULT_TEMPLATES = [
    {
        "name": "Balanced Valley (Echovale Classic)",
        "version": "1.0.0",
        "description": "Temperate meadow valley with balanced resources, 8 founders, and BALANCED conflict preset.",
        "config": {"terrain": "meadow_valley", "climate": "temperate", "conflict_preset": "BALANCED", "starting_food": 80, "starting_wood": 65, "starting_stone": 50, "tech_level": "clockwork_early"},
    },
    {
        "name": "Harsh Frontier Highlands",
        "version": "1.0.0",
        "description": "Dry windy plateau testing resilience, resource scarcity, and CHAOTIC rivalry dynamics.",
        "config": {"terrain": "highlands", "climate": "dry", "conflict_preset": "CHAOTIC", "starting_food": 42, "starting_wood": 38, "starting_stone": 95, "tech_level": "masonry_basic"},
    },
]


def ensure_default_templates(sess: Session) -> None:
    if sess.query(WorldTemplateRow).first():
        return
    for t in DEFAULT_TEMPLATES:
        sess.add(WorldTemplateRow(
            id=f"tpl_{uuid.uuid4().hex[:8]}", name=t["name"], version=t["version"],
            description=t["description"], config_json=t["config"],
        ))
    sess.flush()


def generate_world_from_template(sess: Session, template: WorldTemplateRow, world_name: str, seed: int = 77) -> dict:
    w, tl = seed_fresh_universe(sess, world_name=world_name, timeline_name=f"{template.name} · Prime", seed=seed)
    cfg = template.config_json or {}
    # Apply configured starting resources & conflict preset
    for rkey, ckey in [("food", "starting_food"), ("wood", "starting_wood"), ("stone", "starting_stone")]:
        if ckey in cfg:
            inv = sess.query(InventoryRow).filter_by(timeline_id=tl.id, owner_type="world", resource_key=rkey).first()
            if inv:
                inv.quantity = float(cfg[ckey])
    if cfg.get("conflict_preset"):
        sess.add(WorldRuleRow(timeline_id=tl.id, rule_key="conflict_preset", value_json={"preset": cfg["conflict_preset"]}, description="Generated from World Workshop template"))
    if cfg.get("climate") == "dry":
        tl.weather = "drought"
        tl.temperature_c = 28.0
    create_snapshot(sess, tl.id, label=f"Generated from {template.name}")
    sess.flush()
    return {"world_id": w.id, "timeline_id": tl.id, "name": w.name, "template": template.name}
