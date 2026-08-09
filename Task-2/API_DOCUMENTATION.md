# API Documentation

Base URL: `http://127.0.0.1:8000`. All request and response bodies use JSON.

| Method | URL | Purpose | Success |
|---|---|---|---|
| GET | `/` | API information and documentation links | 200 |
| GET | `/health` | Service health check | 200 |
| POST | `/api/v1/books` | Create a book | 201 |
| GET | `/api/v1/books` | List books, search, and paginate | 200 |
| GET | `/api/v1/books/{book_id}` | Get one book | 200 |
| PUT | `/api/v1/books/{book_id}` | Update supplied book fields | 200 |
| DELETE | `/api/v1/books/{book_id}` | Delete a book | 204 |

## Create a book

`POST /api/v1/books`

```json
{"title":"Clean Code","author":"Robert C. Martin","isbn":"9780132350884","category":"Programming","description":"A book about clean software development.","available":true}
```

Returns the created resource with `id`, `created_at`, and `updated_at`. A duplicate ISBN returns `409` with `{"detail":"A book with this ISBN already exists."}`.

## List, search, and paginate

`GET /api/v1/books?skip=0&limit=20&search=python`

`skip` starts at 0; `limit` is 1–100 (default 20). `search` matches title, author, category, and ISBN, case-insensitively. The response is an array of book objects.

## Get, update, and delete

`GET /api/v1/books/1` returns one book. `PUT /api/v1/books/1` accepts any subset of create fields, for example `{"available":false}`. `DELETE /api/v1/books/1` returns no body. A missing ID returns `404` with `{"detail":"Book not found."}`.

## Validation and errors

Title, author, ISBN, and category are required. Title/author/category cannot be blank; ISBN must be 10–20 characters. Descriptions are optional and limited to 2,000 characters. Invalid request data returns `422 Unprocessable Entity`; duplicate ISBN returns `409 Conflict`.

Interactive documentation is available at `/docs` (Swagger UI) and `/redoc` (ReDoc).
