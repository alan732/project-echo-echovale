# PROJECT ECHO — Echovale

> **Autonomous 3D Artificial-Life & Civilization Simulation Platform (Features 01–45)**

![Status](https://img.shields.io/badge/version-1.0.0--ultimate-e8a849)
![Live Demo](https://img.shields.io/badge/Live%20Demo-Vercel-000000?logo=vercel)
![Features](https://img.shields.io/badge/features-45%2F45-34d399)
![Tables](https://img.shields.io/badge/SQLAlchemy%20tables-101-60a5fa)
![License](https://img.shields.io/badge/license-MIT-zinc)

**Live Demo:** https://project-echo-echovale.vercel.app  
**Repository:** https://github.com/alan732/project-echo-echovale

**PROJECT ECHO (`ECHOVALE`)** is a local-first, 3D autonomous artificial-life and civilization simulation platform where you act as the **Observer**. Eight distinct residents (Elias, Mira, Rowan, Aria, Theo, Nora, Silas, and Lyra) live, work, trade, form memories and beliefs, spread rumors, build structures, debate laws, form factions, experience 20 cause-driven emotions, navigate conflicts and diplomacy, and evolve across parallel timelines inside a living procedural Three.js settlement.

> **Disclaimer:** Artificial residents model human-like behavior through personality traits, emotional states, memories, relationships, and economic dynamics. They do **not** possess actual consciousness or sentience.

---

## Tech Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 19, TypeScript, Vite 6, Three.js, React Three Fiber, Drei, Zustand, Tailwind CSS, Phosphor Icons |
| **Backend** | Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, WebSockets, httpx, psutil |
| **Database** | SQLite (WAL mode local default) · PostgreSQL-compatible via `ECHO_DATABASE_URL` |
| **AI Layer** | Isolated OpenAI-compatible multi-model adapter (`decision`, `conversation`, `research`), async priority queue, cooldowns, Pydantic JSON validation, deterministic offline fallback |
| **Testing** | Pytest (acceptance suites for Features 01–45 + 1/7/30/100/365 sim-day soak test) |

---

## All 45 Implemented Systems

- **Core & Living World (01–11)**: 20-state/core inner world emotions, rumor & gossip network with distortion & withholding, fading/reinforcing episodic memories, strict-visibility secrets, directional friendships & rivalries, 7-resource supply/demand economy, property ownership & businesses, 9-stage autonomous construction, 8 professions & skill XP, culture & traditions, dynamic seasons/weather/droughts.
- **Multiverse & Science (12–25)**: Butterfly Effect side-by-side timeline comparison, audited God Mode interventions, direct resident AI chat, isolated parallel universes, families & generational aging/legacy records, emergent vocabulary, collective discoveries, multiple civilizations & diplomacy, procedural region expansion, read-only AI Research Lab, append-only Historical Archive, reproducible Experiment Creator, Causal Time Machine graph.
- **Civilization Expansion (26–35)**: Perception & Belief system (provenance, uncertainty, contradictions, misunderstandings), Long-Term multi-step Planning engine, Governance/Councils/Laws/Voting, Structured Negotiations & Agreements, Population-level Ecology & Wildlife, Infrastructure/Roads/Supply Routes/Bottlenecks, Migration & knowledge transfer, Echo World Workshop (reusable templates), Decision Observatory (no hidden chain-of-thought), Civilization Resilience & Crisis Recovery.
- **Conflict, War & Human Drama (36–45)**: Advanced 20-emotion depth with recorded triggers & recovery, 9-stage non-graphic personal conflict/combat/injury escalation, Factions & leadership challenges, abstracted autonomous Warfare/Battles/War Exhaustion/Peace/Memorials, Crime & perception-based Justice tribunals, Community Reputation, Revenge/Forgiveness/Reconciliation, Dynamic Story Director, and `PEACEFUL` / `BALANCED` (default) / `CHAOTIC` presets.

---

## Quick Start (Windows PowerShell)

```powershell
git clone https://github.com/alan732/project-echo-echovale.git
cd project-echo-echovale
.\scripts\setup.ps1
.\scripts\start.ps1
```

Open **http://127.0.0.1:5173** (API docs at **http://127.0.0.1:8000/docs**).

### Utility Scripts
- `.\scripts\stop.ps1` — Stop local backend & frontend servers
- `.\scripts\backup.ps1` — Create timestamped SQLite backup in `data/backups/`
- `.\scripts\reset-dev.ps1 -Confirm` — Reset local dev DB and re-run Alembic migrations

### Running Tests
```powershell
cd backend
.\.venv\Scripts\pytest -v
```

---

## Deployment

- **Frontend (Vercel)**: Deploy directly via [vercel.json](vercel.json). Includes an automatic in-browser simulation sandbox fallback when `VITE_API_BASE` is unset, so static previews remain interactive immediately.
- **Backend (Render / Railway / Docker)**: Deploy `backend/` with [backend/Dockerfile](backend/Dockerfile), [render.yaml](render.yaml), or [railway.json](railway.json), then set `VITE_API_BASE` and `VITE_WS_URL` in Vercel. See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

---

## Documentation

- [Product Spec](docs/PRODUCT_SPEC.md) · [Architecture](docs/ARCHITECTURE.md) · [Database Schema (101 Tables)](docs/DATABASE_SCHEMA.md)
- [Simulation Engine](docs/SIMULATION_ENGINE.md) · [AI System](docs/AI_SYSTEM.md) · [API Reference](docs/API_REFERENCE.md)
- [Development Roadmap](docs/DEVELOPMENT_ROADMAP.md) · [Testing Strategy](docs/TESTING_STRATEGY.md) · [Feature Status (01–45)](docs/FEATURE_STATUS.md) · [Deployment Guide](docs/DEPLOYMENT.md)

## Security
- API keys are never hardcoded or exposed to the browser bundle (returned masked as `••••abcd`).
- LLMs never execute arbitrary code or directly mutate the database; every response is Pydantic-validated with deterministic fallback.

## License
MIT © 2026 Alan Dsouza
