# Deployment Guide

## Frontend on Vercel (Instant)

The React 19 + Vite + Three.js frontend deploys directly on **Vercel** using the root [vercel.json](../vercel.json).

- **Standalone Browser Sandbox Mode**: If `VITE_API_BASE` is not configured, the hosted app automatically runs a real client-side simulation loop in your browser (3D village, day/night, weather, 8 autonomous walking/talking residents, needs, 20 emotions, relationships, rumors, economy, governance, ecology, logistics, conflicts, factions, war, justice, and Story Director) so visitors experience Echovale live immediately.
- **Connected Authoritative Mode**: Set these environment variables in Vercel Project Settings to link the hosted UI to a persistent FastAPI backend:
  ```env
  VITE_API_BASE=https://your-backend.onrender.com
  VITE_WS_URL=wss://your-backend.onrender.com/ws
  ```

## Persistent Backend on Render or Railway

Because the FastAPI simulation engine maintains a persistent `asyncio` tick loop, WebSocket connections, and a 101-table SQLAlchemy database, host `backend/` on a persistent container host rather than serverless functions.

### Render (`render.yaml`)
1. Push this repository to GitHub.
2. Connect the repo in Render → Blueprint auto-detects `render.yaml` (`backend/Dockerfile`).
3. Set `ECHO_CORS_ORIGINS` to your Vercel domain (e.g. `https://project-echo-echovale.vercel.app`).
4. Optionally set `ECHO_DATABASE_URL` to a managed PostgreSQL instance.

### Railway (`railway.json`)
1. Create a Railway project from the GitHub repo.
2. Railway automatically builds `backend/Dockerfile` and runs `alembic upgrade head && uvicorn app.main:app`.
3. Add a volume mounted at `/data` if using SQLite, or attach PostgreSQL via `ECHO_DATABASE_URL`.
