# SignalDesk_Hub — Benchmark Comparison Report (Run 3 Certification)

## Branch Summary

| Metric | `v1-guided-hybrid` | `v2-assistant-autonomous` |
|---|---|---|
| **Pytest Suite** | `1/1` PASS (`100%`) | `3/3` PASS (`100%`) |
| **Playwright Interactive E2E (`e2e_user_flows.json`)** | `6/6` PASS (`0` console/page/HTTP errors) | `6/6` PASS (`0` console/page/HTTP errors) |
| **SPD Vision Engine Audit** | `10.0 / 10.0` | `10.0 / 10.0` |
| **Hand-Patched App Code (Run 3)** | `0` lines (100% Assistant blueprint + `tool-task`) | `0` lines (100% Assistant blueprint + `tool-task` + DB-Error Auto-Heal) |
| **DB-Error Auto-Heal Drill** | N/A | Verified (`heal_id: 1`, `atc-0ad619608e` -> `3/3` pytest PASS) |

## Key Run 3 Highlights
- Built from clean `main` (`SPEC_10_PHASES.md` + `e2e_user_flows.json`) using `SPD Advance Assistant` (`:8000`) `POST /api/blueprint/from-doc` + `POST /api/blueprint/execute` (`max_concurrency_workers: 8`, `qwen2.5-coder:7b` orchestrator, Free-tier pool first).
- Live closed-loop DB-Error Auto-Heal (`COORDINATED` mode on `:8765`) detected `event_id: 25` (`exit_code=1`), dispatched `atc-0ad619608e` to `:8000`, turned pytest green (`3/3`), and sealed `run3-v2-db-healed` (`fe6d7c6`).
