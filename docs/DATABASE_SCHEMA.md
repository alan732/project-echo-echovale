# Database Schema (`backend/app/database/models.py`)

Managed by **SQLAlchemy 2.x** and **Alembic** (`alembic/versions/0001_initial_schema.py`). Verified live migration creates **59 normalized relational tables** (SQLite WAL mode locally, PostgreSQL-compatible via `ECHO_DATABASE_URL`).

- **Core**: `worlds`, `timelines`, `world_snapshots`, `world_events`, `world_rules`, `world_regions`, `locations`
- **Characters**: `characters`, `character_traits`, `character_needs`, `character_emotions`, `character_goals`, `character_memories`, `memory_summaries`, `character_secrets`, `character_relationships`, `skill_definitions`, `professions`, `character_skills`, `character_life_events`
- **Social**: `conversations`, `conversation_messages`, `rumors`, `rumor_versions`, `rumor_transmissions`, `character_knowledge`, `language_terms`, `language_usage`, `traditions`
- **Economy & Construction**: `resource_types`, `inventories`, `trade_transactions`, `businesses`, `properties`, `property_ownership`, `construction_projects`, `construction_materials`, `buildings`
- **Civilization, Environment & Generations**: `civilizations`, `civilization_members`, `territories`, `diplomacy`, `weather_history`, `discoveries`, `discovery_transmissions`, `families`, `family_relationships`, `legacy_records`
- **Multiverse, Experiments, Lab & Audit**: `causal_links`, `experiments`, `experiment_variables`, `experiment_runs`, `experiment_metrics`, `research_reports`, `research_hypotheses`, `ai_provider_profiles`, `ai_request_logs`, `intervention_logs`
