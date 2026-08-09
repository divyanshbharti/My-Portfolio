# REST API

All document endpoints require `Authorization: Bearer <JWT>`.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/api/auth/register` | Register `{name,email,password,confirm_password}` and receive a token |
| POST | `/api/auth/login` | Log in with `{email,password}` |
| GET | `/api/auth/me` | Current safe user profile |
| POST/GET | `/api/documents` | Create/list accessible documents |
| GET/PUT/DELETE | `/api/documents/{id}` | Read, update (with `expected_revision`), or owner-delete |
| POST/GET | `/api/documents/{id}/collaborators` | Owner adds; members list collaborators |
| DELETE | `/api/documents/{id}/collaborators/{user_id}` | Owner removes collaborator |
| GET | `/api/documents/{id}/versions` | List version snapshots |
| GET | `/api/documents/{id}/versions/{version_id}` | Read one snapshot |
| POST | `/api/documents/{id}/restore/{version_id}` | Owner restores a snapshot |

`POST /api/documents` accepts `{title, description?, document_type: "note"|"code", language?, content?}`. A note cannot have a programming language. `PUT` accepts changed fields and optional `expected_revision`; stale revisions return `409`. Typical errors: `401` invalid/missing token, `403` permission denied, `404` missing resource, `409` duplicate/stale state, `422` invalid input.
