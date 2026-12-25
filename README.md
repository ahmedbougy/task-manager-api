# Task Manager API

REST API for task management with JWT authentication.

## Features
- User registration and login (JWT).
- Full CRUD for tasks.
- Authorization: each user can only access their own tasks.
- `pytest` test suite (23 tests).

## Tech Stack
- **Backend:** Flask, SQLAlchemy, Flask-JWT-Extended, Flask-Migrate
- **Database:** PostgreSQL (Docker locally, Render in production)
- **Testing:** pytest
- **Deployment:** gunicorn, Render

## Local Setup

### Prerequisites
- Python 3.11+
- Docker Desktop

### Steps
1. Clone the repository:
   ```bash
   git clone <repo-url>
   cd task-manager-api