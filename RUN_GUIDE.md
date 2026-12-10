# SignalDesk Hub - Run Guide & Operations Manual

SignalDesk Hub is an advanced, high-performance operational control center featuring real-time telemetry, asynchronous SQLAlchemy 2.0 / aiosqlite database persistence, automated runbook orchestration, SLA management, and a robust FastAPI backend.

---

## 1. System Requirements & Prerequisites

- **Python**: 3.10 or higher
- **Package Manager**: `pip` and `venv`
- **Supported Operating Systems**: Linux, macOS, Windows (via WSL / PowerShell)

---

## 2. Installation & Environment Setup

1. **Clone or Navigate to the Workspace Directory**:
   cd /mnt/d/Project_Files/SPD_Benchmark_Lab/SignalDesk_Hub

2. **Create and Activate a Python Virtual Environment**:
   python3 -m venv venv
   source venv/bin/activate   # On Windows: venv\Scripts\activate

3. **Install Dependencies**:
   pip install --upgrade pip
   pip install -r requirements.txt

---

## 3. Running the FastAPI Backend Server

SignalDesk Hub utilizes modern FastAPI with asynchronous lifespan management and SQLAlchemy 2.0.

To start the application server using Uvicorn:
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

- **API Documentation**: Once running, open your browser and navigate to:
  - Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
  - ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **Frontend Workspace**: [http://localhost:8000/](http://localhost:8000/)

---

## 4. API Endpoints Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| **GET** | `/api/health` | Returns system health status (`{"status": "healthy"}`) |
| **GET** | `/api/presets` | Retrieves all saved configuration presets |
| **POST** | `/api/presets` | Creates a new configuration preset |
| **GET** | `/` | Serves the main SignalDesk Hub static web workspace |

---

## 5. Running Automated Tests

SignalDesk Hub comes equipped with a comprehensive test suite covering database persistence, lifespan handlers, API routers, and core engines.

Execute the test suite using `pytest`:
pytest -v