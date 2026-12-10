# SignalDesk Hub — 10-Phase Engineering Specification & Strict `#dom-id` Contract

Interactive Incident Command, SLA Rule Engine, Runbook Pipeline & Live Audit Console.
Stack: **FastAPI + SQLite WAL + Vanilla ES6/SVG UI** (zero external CDNs, zero `.env` or secret files).

## Mandatory `#dom-id` Contract (Verified by AST/DOM-ID Gate & Playwright E2E)

### Header & KPI Strip
- `#health-badge` (shows `WAL Online`), `#kpi-open-incidents`, `#kpi-sla-breaches`, `#kpi-runbooks`, `#kpi-audit-events`
- `#btn-refresh-all`, `#input-incident-search`, `#select-severity-filter`, `#btn-filter-apply`, `#btn-filter-clear`

### Incident Command & Triage Panel (`#tab-incidents`, `#pane-incidents`)
- `#btn-new-incident`, `#modal-new-incident`, `#input-inc-title`, `#select-inc-severity`, `#input-inc-service`, `#input-inc-sla-mins`, `#btn-create-incident-confirm`, `#btn-close-inc-modal`
- `#incident-list`, `.btn-ack-incident`, `.btn-resolve-incident`, `.btn-escalate-incident`
- `#sla-chart-svg` (non-zero visible SVG chart of incident SLA countdowns / severity distribution)

### SLA Rule Engine (`#tab-sla`, `#pane-sla`)
- `#input-rule-name`, `#input-rule-threshold`, `#select-rule-action`, `#btn-add-sla-rule`, `#btn-eval-sla-rules`, `#sla-rules-list`

### Runbook Pipeline (`#tab-runbooks`, `#pane-runbooks`)
- `#btn-add-runbook`, `#input-runbook-name`, `#input-runbook-steps`, `#btn-exec-runbook`, `#runbook-list`, `#runbook-status-banner`

### Live Audit Console & Portable I/O (`#tab-audit`, `#pane-audit`)
- `#audit-log-list`, `#btn-emit-audit`, `#btn-export-bundle`, `#btn-import-bundle`, `#io-bundle-textarea`, `#io-status-banner`

### Shared Cross-File Interface Contract Integrations
- Navigation Sidebar: `#sidebarNav`
- Main Content Workspace: `#mainWorkspace`
- Settings Modal: `#settingsModal`
- Status Notification: `#statusToast`

---

## 10-Phase Build Plan
1. **P01 — Core App & SQLite WAL Schema:** `app/db.py` (WAL mode, `incidents`, `sla_rules`, `runbooks`, `audit_logs` tables, seed data), `app/main.py` (`GET /api/health` returning `{"status": "healthy"}`, `GET /api/summary`, static mount).
2. **P02 — Incident CRUD & Lifecycle:** `POST/GET /api/incidents`, `PATCH /api/incidents/{id}/ack`, `resolve`, `escalate`, search/severity filter.
3. **P03 — SLA Rule Engine & Breach Evaluator:** `app/sla_engine.py`, `POST/GET /api/sla/rules`, `POST /api/sla/evaluate`.
4. **P04 — Runbook Pipeline & Step Executor:** `app/runbooks.py`, `POST/GET /api/runbooks`, `POST /api/runbooks/{id}/execute`.
5. **P05 — Live Audit Trail & Portable JSON Export/Import:** `app/audit.py`, `GET/POST /api/audit`, `GET /api/bundle/export`, `POST /api/bundle/import`.
6. **P06 — Base HTML Shell & Dark Command Theme:** `static/index.html`, `static/styles.css` (all mandatory `#dom-id`s including shared `#sidebarNav`, `#mainWorkspace`, `#settingsModal`, `#statusToast`, zero external CDNs).
7. **P07 — Incident Command & SVG SLA Chart JS:** `static/app.js` (wire header KPIs, search/filter, modal create, ack/resolve/escalate, `#sla-chart-svg`).
8. **P08 — SLA Rules, Runbook Pipeline & Audit/IO JS:** `static/app.js` (wire `#tab-sla`, `#tab-runbooks`, `#tab-audit`, export/import).
9. **P09 — Full Backend Pytest Suite:** `tests/test_phase1_to_5.py` covering all APIs, SQLite WAL, SLA evaluation, runbook execution, and bundle roundtrip.
10. **P10 — E2E Contract Audit & Run Guide:** `README.md`, `RUN_GUIDE.md`, and final verification of `e2e_user_flows.json`.