# AI System (`backend/app/ai/provider.py`)

- **Multi-Model Profiles**: `ai_provider_profiles` stores independent configs for `decision`, `conversation`, and `research` roles.
- **No Hardcoded Providers or Keys**: Configure any OpenAI-compatible `/chat/completions` endpoint in **Settings** (`AI_BASE_URL`, `API_KEY`, `MODEL_NAME`). Keys are masked (`••••abcd`) on read and never returned raw.
- **Queue & Cooldowns**: Bounded priority `asyncio.PriorityQueue` with configurable concurrency and per-character cooldowns ensures LLMs are never called per frame.
- **Structured JSON Validation & Safe Fallback**: Every response is validated via Pydantic (`AIDecisionSchema`, `AIChatReplySchema`) with no chain-of-thought requested. Unavailable endpoints fall back seamlessly to deterministic behavior.
- **Monitoring**: Latency, status (`ok`/`fallback`/`error`), prompt tokens, completion tokens, and errors are logged to `ai_request_logs`.
