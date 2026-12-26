# PROJECT ECHO — Product Specification (v1.0 Ultimate Edition)

PROJECT ECHO (`ECHOVALE`) is a local-first autonomous artificial-life and civilization simulation platform where the user acts as the Observer. Residents model human-like behavior through personality traits, emotions, memories, relationships, professions, economy, and social dynamics. **Artificial residents do not possess actual consciousness or sentience.**

## Hardware Baseline Recorded
- OS: Windows 11 Home Single Language
- CPU: 13th Gen Intel Core i3-1315U (6 cores / 8 threads)
- GPU: Intel UHD Graphics (2 GB shared VRAM)
- RAM: 7.6 GB total (~0.7 GB free during build)
- Disk: C: 472.8 / 474.9 GB used (~2.1 GB free)

Because free disk/RAM are tight, v1.0 avoids installing heavy headless Chromium binaries automatically and caps 3D pixel ratio to `dpr={[1, 1.5]}`.

## 25 Feature Scope
All 25 major features are modeled in the SQLAlchemy schema and implemented via modular backend services and 13 frontend navigation views. See [FEATURE_STATUS.md](FEATURE_STATUS.md) for verified implementation status.
