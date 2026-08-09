# Authentication

`POST /api/auth/register` validates name, email, password confirmation, and a minimum eight-character password. Passwords are only stored as bcrypt hashes. It returns a signed, expiring JWT.

`POST /api/auth/login` validates credentials and returns the same token response. It returns a generic HTTP 401 error for invalid credentials to avoid account enumeration.

`GET /api/auth/me` is protected by `Authorization: Bearer <token>`. The backend verifies signature, expiry, user subject, and the current user record before returning profile data.

## Run

Copy `.env.example` to `.env` and replace the development values. Start PostgreSQL using `docker compose up -d db`; then from `backend/` run `pip install -r requirements.txt`, `alembic upgrade head`, and `uvicorn app.main:app --reload`. Run `pytest` from `backend/` to test registration, login rejection, duplicates, and protected profile access.
