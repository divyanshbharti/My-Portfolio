# Testing guide

Backend: run `pytest -q` in `backend`. Tests cover registration/login plus document authorization and version history. The FastAPI test client uses SQLite in memory.

Manual real-time test: register three accounts; share one document with the other two; open it in three browser sessions; type from each user; verify only users in that document receive events; test a viewer cannot edit; close and reopen a session to verify presence and sync.

Frontend: run `npm run build` in `frontend`. Manually verify registration validation, invalid-login messaging, creation, search, sharing, viewer mode, save status, restore, and mobile layout.
