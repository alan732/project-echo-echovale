# API & WebSocket Reference (v1.0 Ultimate Edition)

Base URL: `http://127.0.0.1:8000`

- `GET /api/health` · `GET /api/metrics` (live CPU/RAM/DB/token telemetry)
- `GET /api/world` · `GET /api/locations`
- `POST /api/simulation/{start,resume,pause,speed,step}`
- `GET /api/residents/{id}?include_secrets=true` · `POST /api/residents/{id}/chat`
- `GET /api/memories?character_id=&event_type=`
- `GET /api/social` (6-axis graph, rumors/versions/transmissions, language, traditions)
- `GET /api/economy` · `POST /api/construction/propose`
- `GET /api/civilizations` · `POST /api/regions/expand`
- `GET /api/history?category=all` · `GET /api/causality`
- `GET /api/universes` · `POST /api/universes` · `POST /api/snapshots`
- `POST /api/timelines/branch` · `POST /api/timelines/{id}/activate` · `GET /api/timelines/compare?a=&b=`
- `POST /api/godmode/intervene` · `GET /api/godmode/logs`
- `GET /api/experiments` · `POST /api/experiments` · `POST /api/experiments/{id}/run`
- `GET /api/research` · `POST /api/research/generate?category=overview`
- `GET /api/ai/profiles` · `PUT /api/ai/profiles/{id}` · `POST /api/ai/profiles/{id}/test`
- WebSocket `/ws`: pushes live `world_state` snapshots (~4 Hz).
