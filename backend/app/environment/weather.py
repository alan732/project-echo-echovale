"""Feature 11: Dynamic Seasons, Weather, Temperature, Wind & Agricultural Impact."""
from __future__ import annotations

from sqlalchemy.orm import Session
from app.core.rng import DeterministicRNG
from app.database.models import TimelineRow, WeatherHistoryRow

SEASONS = ("spring", "summer", "autumn", "winter")
SEASON_BASE_TEMP = {"spring": 17.0, "summer": 26.0, "autumn": 13.0, "winter": 3.0}


def compute_season(sim_time_min: float) -> str:
    day = int(sim_time_min // 1440)
    idx = (day // 15) % 4  # 15 sim days per season = 60-day year cycle for lively observation
    return SEASONS[idx]


def crop_yield_modifier(season: str, weather: str) -> float:
    base = {"spring": 1.15, "summer": 1.25, "autumn": 0.95, "winter": 0.45}.get(season, 1.0)
    w_mult = {"clear": 1.0, "golden": 1.08, "rain": 1.22, "overcast": 0.92, "storm": 0.65, "drought": 0.38}.get(weather, 1.0)
    return round(base * w_mult, 2)


def update_environment(sess: Session, tl: TimelineRow, rng: DeterministicRNG, record_history: bool = False) -> bool:
    """Update season, temperature, wind, and occasional organic weather transitions."""
    old_weather = tl.weather
    tl.season = compute_season(tl.sim_time_min)
    minute_of_day = tl.sim_time_min % 1440
    diurnal = -4.0 if (minute_of_day < 360 or minute_of_day > 1200) else (2.5 if 720 <= minute_of_day <= 1020 else 0.0)
    base_t = SEASON_BASE_TEMP[tl.season] + diurnal

    if record_history:
        roll = rng.random()
        if tl.weather in ("rain", "storm", "drought") and roll < 0.35:
            tl.weather = "clear"
        elif roll < 0.08:
            tl.weather = "storm" if tl.season != "summer" else "drought"
        elif roll < 0.24:
            tl.weather = "rain"
        elif (360 <= minute_of_day <= 540) or (1020 <= minute_of_day <= 1185):
            tl.weather = "golden"
        elif tl.weather not in ("rain", "storm", "drought"):
            tl.weather = "clear"

        tl.temperature_c = round(base_t + rng.uniform(-2.0, 2.0), 1)
        tl.wind_kph = round(26.0 + rng.uniform(0, 18) if tl.weather == "storm" else (12.0 + rng.uniform(-4, 6) if tl.weather == "rain" else 6.0 + rng.uniform(-2, 5)), 1)
        sess.add(WeatherHistoryRow(
            timeline_id=tl.id, sim_time_min=tl.sim_time_min, season=tl.season,
            condition=tl.weather, temperature_c=tl.temperature_c, wind_kph=tl.wind_kph,
            crop_modifier=crop_yield_modifier(tl.season, tl.weather),
        ))
    return tl.weather != old_weather
