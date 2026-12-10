# SignalDesk_Hub

SignalDesk_Hub is a modern, high-performance backend API built using FastAPI and SQLAlchemy 2.0 for managing Service Level Agreements (SLA). This project provides a robust framework for evaluating SLA policies and calculating due dates efficiently.

## Table of Contents
- [Overview](#overview)
- [Endpoints](#endpoints)
- [Dependencies](#dependencies)
- [Getting Started](#getting-started)

## Overview
SignalDesk_Hub is designed to handle SLA evaluations, target management, and health checks. It leverages FastAPI's asynchronous capabilities and SQLAlchemy 2.0 for efficient database interactions.

## Endpoints
### GET /api/health
Returns the current status of the API.
- **Response**: `{'status': 'healthy'}`

### POST /api/sla/evaluate
Evaluates an SLA policy based on provided request data.
- **Request Body**:
  {
    "priority": "high",
    "created_at": "2023-10-01T12:00:00Z",
    "first_responded_at": "2023-10-01T12:30:00Z",
    "resolved_at": "2023-10-01T13:00:00Z"
  }
- **Response**: SLA evaluation result.

### GET /api/sla/targets
Retrieves the default SLA targets.
- **Response**: List of default SLA targets.

## Dependencies
SignalDesk_Hub requires the following dependencies:
- FastAPI >= 0.110.0
- SQLAlchemy 2.0+ (>= 2.0.25)
- aiosqlite

These dependencies are managed via `requirements.txt`.

## Getting Started
### Installation
To get started, clone the repository and install the required dependencies:
git clone https://github.com/your-repo/signal-desk-hub.git
cd signal-desk-hub
pip install -r requirements.txt

### Running the Application
To run the application, use the following command:
uvicorn app.main:app --reload

This will start the FastAPI server with automatic reloading during development.

### Testing
SignalDesk_Hub includes unit tests to ensure functionality. You can run the tests using:
pytest

By following these steps, you should be able to set up and run SignalDesk_Hub on your local machine.