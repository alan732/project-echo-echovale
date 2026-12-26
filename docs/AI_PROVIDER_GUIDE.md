# AI Provider Configuration Guide

Echovale supports any **OpenAI-compatible** `/chat/completions` endpoint.

## Option A — Configure in the UI (Recommended)

Click **AI Lab** in the floating top bar:
1. Toggle **Enable AI Agent Reasoning** on.
2. Enter your **API Base URL** (e.g., `https://api.openai.com/v1`, `http://localhost:11434/v1` for Ollama, or `http://127.0.0.1:1234/v1` for LM Studio).
3. Enter your **API Key** (optional for local endpoints). Keys are stored on the backend SQLite table and masked as `••••abcd` in API responses—never echoed to the browser.
4. Enter the **Model Name** (e.g., `gpt-4o-mini`, `llama3.2`, `qwen2.5`).
5. Adjust **Temperature**, **Max Tokens**, **Concurrency**, and **Cooldown (s)**.
6. Click **Test Connection** to verify latency and response validity, then **Save Configuration**.

## Option B — Environment Defaults (`backend/.env`)

Copy `backend/.env.example` to `backend/.env`:
```env
API_BASE_URL=http://localhost:11434/v1
API_KEY=
MODEL_NAME=llama3.2
TEMPERATURE=0.7
MAX_TOKENS=320
AI_ENABLED=true
AI_MAX_CONCURRENCY=2
AI_REQUEST_TIMEOUT_SECONDS=20
AI_DECISION_COOLDOWN_SECONDS=18
```

## Prompt & Validation Guarantees

- Models are explicitly instructed to return **concise JSON only** with **no hidden chain-of-thought**.
- Every action output is validated against `AIDecisionOutput` (action enum, valid location ID, valid target resident ID, length caps).
- Invalid responses or HTTP failures cleanly fall back to deterministic rules and increment the fallback counter visible inside **AI Lab**.
