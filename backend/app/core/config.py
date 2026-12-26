"""Core runtime configuration for Project Echo v1.0 Ultimate Edition."""
from __future__ import annotations

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent
PROJECT_ROOT = BACKEND_ROOT.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BACKEND_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "PROJECT ECHO — Echovale"
    app_version: str = "1.0.0"
    env: str = "development"

    echo_host: str = "127.0.0.1"
    echo_port: int = 8000
    echo_database_url: str = ""  # Optional PostgreSQL or custom SQLite URL
    echo_db_path: str = "../data/echovale_v1.db"
    echo_cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Simulation Kernel defaults
    echo_initial_speed: int = 1
    echo_auto_start: bool = True
    echo_tick_interval_seconds: float = 0.25
    echo_sim_minutes_per_tick_1x: float = 0.5
    echo_checkpoint_every_ticks: int = 40
    echo_snapshot_every_sim_minutes: int = 360

    # AI Provider defaults (never hardcoded secrets)
    api_base_url: str = ""
    api_key: str = ""
    model_name: str = ""
    temperature: float = 0.7
    max_tokens: int = 360
    ai_enabled: bool = False
    ai_max_concurrency: int = 2
    ai_request_timeout_seconds: float = 20.0
    ai_decision_cooldown_seconds: float = 18.0
    ai_retry_limit: int = 1

    @property
    def db_file_path(self) -> Path:
        p = Path(self.echo_db_path)
        return p.resolve() if p.is_absolute() else (BACKEND_ROOT / p).resolve()

    @property
    def database_url(self) -> str:
        if self.echo_database_url.strip():
            return self.echo_database_url.strip()
        db_file = self.db_file_path
        db_file.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{db_file.as_posix()}"

    @property
    def cors_origins_list(self) -> list[str]:
        origins = [o.strip() for o in self.echo_cors_origins.split(",") if o.strip()]
        return origins or ["http://127.0.0.1:5173"]


def get_settings() -> Settings:
    return Settings()
