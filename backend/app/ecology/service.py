"""Feature 30: Population-level Ecology, Forests, Wildlife & Food Chain Feedback."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.database.expansion_models import EcologyStateRow, WildlifePopulationRow
from app.database.models import WorldRegionRow


def ensure_ecology(sess: Session, timeline_id: str) -> None:
    regs = sess.query(WorldRegionRow).filter_by(timeline_id=timeline_id).all()
    for reg in regs:
        if not sess.get(EcologyStateRow, reg.id):
            sess.add(EcologyStateRow(
                region_id=reg.id, timeline_id=timeline_id,
                forest_cover_pct=74.0 if reg.biome == "forest" else 58.0,
                soil_fertility_pct=84.0 if reg.biome == "meadow" else 65.0,
                plant_biomass=76.0, water_quality_pct=88.0, balance_index=78.0, depletion_stress=6.0,
            ))
            for sp, role, pop in [
                ("Valley Deer", "herbivore", 38.0),
                ("Ridge Wolves", "predator", 9.0),
                ("Brook Trout", "fish", 64.0),
                ("Meadow Bees", "pollinator", 72.0),
            ]:
                sess.add(WildlifePopulationRow(
                    timeline_id=timeline_id, region_id=reg.id, species=sp,
                    role=role, population=pop, carrying_capacity=120.0, habitat_health=80.0,
                ))
    sess.flush()


def step_ecology(sess: Session, timeline_id: str, *, weather: str, season: str, wood_harvested: float = 0.0, sim_time_min: float = 0.0) -> float:
    """Update population-level ecology & return agricultural pollination/soil modifier."""
    ensure_ecology(sess, timeline_id)
    states = sess.query(EcologyStateRow).filter_by(timeline_id=timeline_id).all()
    if not states:
        return 1.0
    rain_boost = 0.8 if weather in ("rain", "storm") else (-1.2 if weather == "drought" else 0.15)
    winter_mod = -0.5 if season == "winter" else 0.3

    avg_fertility = 0.0
    for st in states:
        st.forest_cover_pct = round(max(10.0, min(98.0, st.forest_cover_pct + 0.25 - wood_harvested * 0.12 + (0.2 if weather == "rain" else 0))), 2)
        st.soil_fertility_pct = round(max(20.0, min(100.0, st.soil_fertility_pct + rain_boost * 0.5 + winter_mod * 0.2)), 2)
        st.plant_biomass = round(max(12.0, min(100.0, st.plant_biomass + rain_boost + winter_mod)), 2)
        st.water_quality_pct = round(max(25.0, min(100.0, st.water_quality_pct + (0.4 if weather == "rain" else -0.1))), 2)
        st.depletion_stress = round(max(0.0, min(100.0, 100.0 - (st.forest_cover_pct * 0.5 + st.soil_fertility_pct * 0.5))), 2)
        st.balance_index = round((st.forest_cover_pct + st.soil_fertility_pct + st.plant_biomass + st.water_quality_pct) / 4.0, 1)
        st.updated_sim_time = sim_time_min
        avg_fertility += st.soil_fertility_pct

        # Simple Lotka-Volterra-inspired food chain updates
        pops = sess.query(WildlifePopulationRow).filter_by(region_id=st.region_id).all()
        herb = next((p for p in pops if p.role == "herbivore"), None)
        pred = next((p for p in pops if p.role == "predator"), None)
        for p in pops:
            p.habitat_health = st.balance_index
            if p.role == "herbivore":
                pred_pressure = (pred.population * 0.12) if pred else 0.0
                growth = (st.plant_biomass / 100.0) * 1.4 - pred_pressure
                p.population = round(max(4.0, min(p.carrying_capacity, p.population + growth - (p.population / p.carrying_capacity) * 0.8)), 1)
            elif p.role == "predator" and herb:
                food_ok = herb.population / 35.0
                p.population = round(max(2.0, min(35.0, p.population + (food_ok - 0.85) * 0.45)), 1)
            else:
                p.population = round(max(8.0, min(p.carrying_capacity, p.population + rain_boost * 0.8 + winter_mod * 0.4)), 1)

    sess.flush()
    avg_fertility /= len(states)
    return round(max(0.55, min(1.35, 0.55 + (avg_fertility / 100.0) * 0.65)), 2)
