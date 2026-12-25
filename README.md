# Task Manager API

REST API for task management with JWT authentication.

**Live API:** https://task-manager-api-7fsk.onrender.com

> ⚠️ **Note:** Render Free spins down after 15 minutes of inactivity. The first request may take up to 50 seconds.

## Features
- User registration and login (JWT).
- Full CRUD for tasks.
- Authorization: each user can only access their own tasks.
- `pytest` test suite (23 tests).

## Tech Stack
- **Backend:** Flask, SQLAlchemy, Flask-JWT-Extended, Flask-Migrate
- **Database:** PostgreSQL (Docker locally, Neon in production)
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
   ```
2. Create a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\Activate.ps1  # Windows
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and update values:
   ```bash
   copy .env.example .env
   ```
5. Start PostgreSQL:
   ```bash
   docker compose up -d
   ```
6. Run migrations:
   ```bash
   flask --app run db upgrade
   ```
7. Start the app:
   ```bash
   flask --app run run
   ```

## Endpoints

### Auth
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register` | Register a new user |
| POST | `/api/auth/login` | Login (returns JWT) |

**Register example:**
```text
POST /api/auth/register
{"email": "test@example.com", "password": "secret123"}
-> 201 {"message": "User created successfully", "user": {...}}
```

### Tasks (JWT required)
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/tasks` | Create a task |
| GET | `/api/tasks` | List user's tasks |
| GET | `/api/tasks/<id>` | Get a single task |
| PUT | `/api/tasks/<id>` | Update a task |
| DELETE | `/api/tasks/<id>` | Delete a task |

## Tests
```bash
python -m pytest -v  # 23 passed
```

## Deployment
- **Platform:** Render (Web Service)
- **Database:** Neon (PostgreSQL)
- **URL:** https://task-manager-api-7fsk.onrender.com