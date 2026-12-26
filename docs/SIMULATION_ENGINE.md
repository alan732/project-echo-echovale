# Simulation Engine (`backend/app/simulation/kernel.py`)

The backend owns the authoritative simulation state; the 3D frontend is strictly a visualization and control surface.

## Fixed Tick Cycle
1. Advance `sim_tick` and `sim_time_min` using configurable speed (`1x`, `5x`, `20x`) or manual step.
2. On hour crossings: update season/weather/temp/wind, decay memory strength inversely proportional to importance & recall count, recalculate dynamic supply/demand market prices.
3. On day crossings: age living residents (preserving `legacy_records` on departure), run diplomacy step, occasionally chart new procedural regions, advance or propose autonomous construction.
4. Update every resident's physiological needs & 10 inner-world emotions from real conditions (never random noise).
5. Advance Dijkstra waypoint movement along Echovale paths.
6. Resolve completed actions (production, atomic trade transactions, skill XP, discoveries, construction progress).
7. Execute deterministic utility scoring and opportunistically queue cooldown-gated AI decisions.
8. Trigger spontaneous conversations carrying rumors, distortion/withholding checks, emergent vocabulary, discovery sharing, and recorded `causal_links`.
9. Persist RNG state & periodic full SHA-256 hashed snapshots for isolated timeline branching.
