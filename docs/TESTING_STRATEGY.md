# Testing Strategy & Actual Verification Results

## Backend (`pytest`)
Run:
```powershell
cd backend
.\.venv\Scripts\pytest tests/test_ultimate_v1.py -v
```
Latest verified run: **6/6 passed** (~8.8s):
- `test_phase0_phase1_world_snapshot_and_eight_official_residents`
- `test_phase2_secrets_visibility_and_memory_fading`
- `test_phase4_atomic_trade_skills_and_construction_lifecycle`
- `test_phase5_phase6_phase7_phase8_branch_isolation_aging_and_lab`
- `test_long_running_soak_1_7_30_100_365_days` (1, 7, 30, 100, and 365 sim-day horizons checking monotonic event sequence ordering & resident consistency)
- `test_end_to_end_api_routes_and_chat`

## Frontend & E2E
- TypeScript strict check (`npx tsc --noEmit`) & Vite production build (`npm run build`).
- Interactive browser E2E checks via built-in browser agent (Playwright Chromium download skipped intentionally to respect the host's 2.1 GB free disk limit).
