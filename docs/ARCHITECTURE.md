# PROJECT ECHO — Architecture (v1.0 Modular Monolith)

```
backend/app/
├── api/               FastAPI REST routers covering all 13 UI views
├── core/              Settings, structured JSON logging, deterministic PRNG
├── database/          SQLAlchemy 2.x (59 normalized tables) + Alembic migrations
├── simulation/        Authoritative kernel, Dijkstra pathfinding, events, SHA-256 snapshots
├── characters/        Aging, life stages & preserved legacy records
├── cognition/         10 inner-world emotions & strict secret visibility
├── memories/          Episodic memory fading, reinforcement & compact summaries
├── social/            6-axis relationships, rumors/distortion, language & traditions
├── economy/           7 resources, atomic trades, pricing, businesses, properties, skills
├── construction/      9-stage autonomous construction lifecycle
├── civilization/      Discoveries, multiple civilizations, diplomacy & region expansion
├── environment/       Seasons, temp, wind, weather & crop yield modifiers
├── timelines/         Isolated snapshot branching, universes, comparison & causal graph
├── research/          Read-only AI Research Lab reports & hypotheses
├── ai/                Multi-model OpenAI-compatible adapter, priority queue & token logs
└── websocket/         Real-time broadcast hub

frontend/src/
├── app/               13-view collapsible icon rail shell
├── three/             Procedural 3D Echovale Canvas (Intel UHD tuned dpr [1, 1.5])
├── features/          World, Residents/Chat, Social, Memories, Economy, Civ, History, God Mode, Experiments, Universes, Research Lab, Settings
├── stores/            Zustand live world & camera state
├── services/          Typed REST + reconnecting WebSocket client
└── types/             Shared TypeScript interfaces
```
