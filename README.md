# SignalDesk Hub

SignalDesk Hub is a high-performance, resilient operations center and telemetry monitoring dashboard powered by FastAPI, SQLAlchemy 2.0 (async), and modern web technologies. Designed for high-throughput environments, it provides real-time state tracking, automated runbook orchestration, SLA management, and comprehensive audit logging.

## Core Architectural Features

- **Asynchronous Backend Core**: Built on **FastAPI** with `asynccontextmanager` lifecycle management and fully asynchronous database operations via **SQLAlchemy 2.0+** and **aiosqlite**.
- **Runbook Engine**: Automated step-by-step execution framework (`app.runbooks`) for incident response, health checks, and state transitions.
- **SLA & Telemetry Engine**: Continuous uptime and latency monitoring with automated alerting triggers (`app.sla_engine`).
- **Comprehensive Audit Trail**: Immutable transaction and event logging (`app.audit`) for governance, compliance, and debugging.
- **Modular Frontend Workspace**: Responsive dark-mode dashboard adhering to strict DOM control contracts (`#sidebarNav`, `#mainWorkspace`, `#settingsModal`, `#statusToast`).

---

## Workspace Architecture & File Structure

SignalDesk_Hub/
├── app/
│   ├── __init__.py
│   ├── audit.py          # AuditLogger & AuditEvent definitions
│   ├── db.py             # Async SQLite engine & Session local setup
│   ├── main.py           # FastAPI application, routes, and lifespan handlers
│   ├── runbooks.py       # Runbook execution engine & step models
│   └── sla_engine.py     # SLA monitoring & evaluation engine
├── static/
│   ├── app.js            # Client-side dynamic dashboard logic
│   ├── index.html        # Main SPA interface with standard DOM elements
│   └── styles.css        # Responsive dark-mode styling
├── tests/
│   └── test_phase1_to_5.py # Comprehensive async test suite
├── requirements.txt      # Project dependencies
└── SPEC_10_PHASES.md     # Architectural specification roadmap

---

## API Endpoints

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/` | `GET` | Renders the primary dashboard UI (`index.html`) |
| `/api/health` | `GET` | Returns system health status (`{"status": "healthy"}`) |
| `/api/presets` | `GET` | Retrieves all saved configuration presets |
| `/api/presets` | `POST` | Creates a new operational configuration preset |

---

## Getting Started

### 1. Installation & Environment Setup

Ensure Python 3.10+ is installed, then install the required dependencies:

pip install -r requirements.txt

### 2. Running the Application

Launch the FastAPI server using Uvicorn:

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

Open your browser and navigate to `http://localhost:8000`.

### 3. Running Tests

Execute the test suite using `pytest`:

pytest -v