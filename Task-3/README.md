# CollabSpace

A real-time collaborative note and coding workspace built for Internship Task 3. Users register, create documents, share them with editor/viewer roles, and collaborate in document-specific WebSocket rooms.

## Features

- JWT registration, login, protected API routes and logout
- Notes and language-labelled coding files
- Document CRUD, search, sharing, editor/viewer permissions and version restore
- Authenticated WebSocket rooms, live updates, online presence, typing events and reconnect attempts
- Revision-based synchronization: the server accepts an update only at its current revision. Conflicting clients receive the latest canonical content. This is a deliberate serialized-update strategy, not full OT/CRDT.
- Debounced real-time persistence and version snapshots

## Stack and architecture

React + Vite + TypeScript is the responsive client. FastAPI provides REST endpoints and native WebSockets. PostgreSQL/SQLAlchemy persist users, documents, memberships and history.

```text
React client -- REST/JWT --> FastAPI -- SQLAlchemy --> PostgreSQL
React client <--- WebSocket document room ---> FastAPI ---> connected room members
```

See [architecture](docs/architecture.md), [API documentation](docs/api.md), [WebSocket protocol](docs/websocket.md), and [testing guide](docs/testing.md).

## Run locally

1. Copy `.env.example` to `.env` and replace `JWT_SECRET` and `POSTGRES_PASSWORD` with secure values.
2. Start PostgreSQL: `docker compose up -d db`
3. Backend: `cd backend`, `python -m venv .venv`, activate it, `pip install -r requirements.txt`, `alembic upgrade head`, then `uvicorn app.main:app --reload`.
4. Frontend: `cd frontend`, `npm install`, then `npm run dev`.

Alternatively start all services with `docker compose up --build`; open `http://localhost:5173`.

## Test

Run `pytest -q` from `backend`. The backend test suite uses an isolated SQLite database. Run `npm run build` from `frontend` for TypeScript and production-build validation.

## Multi-user demonstration

Register User A, B and C. A creates a document and adds B/C by their registration email. Open the same document in three browser sessions. Each user will join the same room; edits and presence updates appear without refresh. Close C's tab and observe the leave event; reopen it to receive the latest synchronized content.

## Security notes

Passwords are bcrypt hashes; JWTs authenticate HTTP and WebSocket connections; authorization is enforced server-side; SQLAlchemy parameterization protects database queries; CORS is configurable; secrets are read from environment variables. Do not use the example secrets in deployment.
