# Library Management REST API

A beginner-friendly FastAPI project for Internship Task 2: RESTful API Development. It stores library books in SQLite and exposes complete CRUD endpoints through HTTP and JSON.

## Features

- Create, list, retrieve, update, and delete books
- SQLite persistence through SQLAlchemy 2.x
- Pydantic validation and safe `404`, `409`, and `422` errors
- ISBN uniqueness, search, and pagination
- Swagger UI, ReDoc, health check, and automated tests

The official requirement is CRUD with functional API endpoints and documentation. Search, pagination, test isolation, and health checks are professional enhancements.

## Architecture

```text
HTTP request -> FastAPI route -> Pydantic validation -> CRUD service
             -> SQLAlchemy ORM -> SQLite database -> JSON response
```

FastAPI is the web framework. REST means resources are addressed by URLs and acted on with HTTP verbs: `POST` creates, `GET` reads, `PUT` updates, and `DELETE` removes. JSON is the structured data format exchanged with clients. SQLAlchemy is an ORM: it maps Python classes such as `Book` to database tables, so application code uses Python objects rather than hand-written SQL.

## Project structure

```text
library_api/
├── app/
│   ├── database.py      # engine, session factory, Base, get_db dependency
│   ├── models.py        # Book table definition
│   ├── schemas.py       # request validation and response shapes
│   ├── crud.py          # database operations
│   └── main.py          # FastAPI application and routes
├── tests/test_books.py  # isolated API integration tests
├── API_DOCUMENTATION.md
├── requirements.txt
├── .env.example
└── .gitignore
```

`Book` has an ID, title, author, unique ISBN, category, optional description, availability flag, and creation/update timestamps. `models.py` defines database storage; `schemas.py` defines what the API accepts and returns. Keeping them separate prevents database concerns leaking into the public API.

## Installation

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Optional configuration: copy `.env.example` to `.env` and set `DATABASE_URL`. It is loaded on startup; the default is `sqlite:///./library.db`.

## Run and test

```bash
uvicorn app.main:app --reload
pytest -q
```

Uvicorn is the ASGI server. `app.main:app` means “load the `app` object from `app/main.py`;” `--reload` restarts the development server after code changes. Open [Swagger UI](http://127.0.0.1:8000/docs) to use **Try it out**, or [ReDoc](http://127.0.0.1:8000/redoc) for reference-style documentation. Swagger is interactive; ReDoc is optimized for reading.

## Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | `{"status":"healthy"}` |
| POST | `/api/v1/books` | Create a book (`201`) |
| GET | `/api/v1/books` | List books; supports `skip`, `limit`, `search` |
| GET | `/api/v1/books/{id}` | Read one book |
| PUT | `/api/v1/books/{id}` | Update supplied fields |
| DELETE | `/api/v1/books/{id}` | Delete (`204`, empty body) |

Example creation request:

```json
{
  "title": "Clean Code",
  "author": "Robert C. Martin",
  "isbn": "9780132350884",
  "category": "Programming",
  "description": "A book about clean software development.",
  "available": true
}
```

See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for request parameters, response behavior, validation, and errors.

## Request lifecycle

For `POST /api/v1/books`, FastAPI receives JSON, Pydantic validates it, the route checks ISBN uniqueness, `crud.py` creates a SQLAlchemy `Book`, SQLite commits it, and Pydantic serializes the returned object as JSON. GET queries it, PUT changes only fields supplied with `exclude_unset=True`, and DELETE removes it then returns `204`.

`get_db()` is a FastAPI dependency (`Depends(get_db)`) that creates one SQLAlchemy session per request and closes it afterward. The engine manages database connectivity; `sessionmaker` creates sessions; `Base` collects the model metadata used to create tables.

## Testing

`tests/test_books.py` covers health, creation, list/read, search, pagination, update, deletion, missing resources, duplicate ISBN, and invalid input. It overrides the database dependency so tests use `test_library.db`, not the application database.

## GitHub and submission

```bash
git init
git add .
git commit -m "feat: implement library REST API"
git branch -M main
git remote add origin <GITHUB_REPOSITORY_URL>
git push -u origin main
```

Capture screenshots of the project tree, running server, Swagger, each CRUD operation, a `404` or `409`, `pytest -q`, and the GitHub repository.

Checklist: CRUD works; SQLite is connected; search/pagination/validation work; `/docs` and `/redoc` open; tests pass locally; documentation is committed; screenshots are captured.

## Viva quick answers

1. **What is REST?** A style where resources use URLs and standard HTTP methods.
2. **Why use FastAPI?** It provides fast route creation, validation, and automatic docs.
3. **What is CRUD?** Create, Read, Update, Delete.
4. **Why Pydantic?** It validates incoming data before business logic runs.
5. **What is an ORM?** A layer mapping Python classes to database tables.
6. **Why unique ISBN?** One ISBN should identify one book edition.
7. **What is `404`?** The requested book does not exist.
8. **What is `409`?** A request conflicts with existing data, here a duplicate ISBN.
9. **What is `422`?** Request input failed validation.
10. **Why pagination?** It limits large responses and reduces database/client work.
11. **Why version `/api/v1`?** Future versions can evolve without breaking clients.
12. **Why dependency injection?** It supplies database sessions cleanly and makes tests replaceable.
13. **What is JSON?** A lightweight text format used to send structured API data.
14. **What is an endpoint?** A URL and HTTP method that provide one API operation.
15. **What does `201 Created` mean?** A new resource was successfully stored.
16. **Why is DELETE `204`?** Deletion succeeded and there is no response body to send.
17. **What is SQLite?** A small file-based relational database, ideal for this project.
18. **What is a database session?** A unit of work SQLAlchemy uses to query and commit changes.
19. **What does `commit()` do?** It permanently saves the transaction to the database.
20. **What does `refresh()` do?** It reloads database-generated values such as IDs and timestamps.
21. **How does search work?** SQLAlchemy builds a filtered query across title, author, category, and ISBN.
22. **Why avoid raw SQL strings?** ORM expressions safely parameterize values and reduce injection risk.
23. **What is Swagger UI?** An interactive browser interface for trying documented endpoints.
24. **What is ReDoc?** A clean, read-oriented API documentation interface.
25. **Why are schemas separate from models?** API contracts and database storage can change independently.
26. **Why use a test database?** Tests must not create, modify, or delete real library data.
27. **What does pytest do?** It discovers and runs automated tests, then reports results.
28. **What is `GET /health` for?** Monitoring systems can quickly check whether the service responds.
29. **What does `skip` mean?** It skips earlier rows before returning a page of results.
30. **Why cap `limit` at 100?** It prevents clients requesting unreasonably large responses.
31. **What is Git?** A version-control system that records project history.
32. **What is GitHub?** A hosted collaboration platform for Git repositories.
33. **Why do production apps use migrations?** They version database schema changes safely.
34. **Why add authentication in production?** It identifies users before allowing protected actions.
35. **What is input validation?** Checking that client data has the expected types and constraints.

## Production improvements

For real deployment, add PostgreSQL, Alembic migrations, authentication/authorization, rate limiting, structured logging, monitoring, Docker, CI/CD, backups, HTTPS behind a reverse proxy, and security scanning. These are intentionally outside this internship-sized implementation.
