# SignalDesk Hub Run Guide

## Overview
This guide provides step-by-step instructions for setting up and running the SignalDesk Hub project, which includes backend services and frontend components.

## Prerequisites
- Python 3.8 or higher
- Node.js (for frontend build)
- SQLite database

## Setup Instructions

### Backend Setup

1. **Install Dependencies**
   pip install -r requirements.txt

2. **Initialize Database**
   alembic upgrade head

3. **Run the Application**
   uvicorn app.main:app --reload

### Frontend Setup

1. **Install Node.js Dependencies**
   cd static/js
   npm install

2. **Build the Frontend**
   npm run build

3. **Serve Static Files**
   Ensure that your web server is configured to serve files from the `static` directory.

## Testing

1. **Run Unit Tests**
   pytest tests/test_phase1_to_5.py

2. **Integration Tests (if applicable)**
   - Configure and run integration tests as per project requirements.

## Deployment

1. **Containerize Application**
   - Use Docker to containerize the application for deployment.
   - Example `Dockerfile`:
     FROM python:3.9-slim

     WORKDIR /app

     COPY requirements.txt .
     RUN pip install -r requirements.txt

     COPY . .

     CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

2. **Deploy to Cloud**
   - Deploy the containerized application to a cloud provider of your choice.

## Documentation

- Refer to the [SignalDesk Hub API documentation](https://signaldesk-hub.readthedocs.io/) for detailed information on endpoints and usage.
- The [GitHub repository](https://github.com/your-repo/signaldesk-hub) contains additional resources and contributions.

By following these steps, you should be able to successfully set up, run, test, and deploy the SignalDesk Hub project.