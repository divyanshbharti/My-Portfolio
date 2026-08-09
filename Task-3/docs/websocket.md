# WebSocket protocol

Connect to `ws://localhost:8000/ws/documents/{document_id}?token=<JWT>`. The server validates the JWT and document role before accepting, so rooms are isolated by document ID.

Client messages:

```json
{"type":"document_update","content":"latest text","base_revision":4}
```

`cursor_update`, `typing_start`, and `typing_stop` are also accepted. A document update is accepted only when `base_revision` equals the server revision; the server persists it, creates a version snapshot, increments the revision, and broadcasts it. On a conflict, it returns `{ "type": "conflict", "content": "…", "revision": 5 }` to that client.

Server messages include `sync_document` (initial latest document plus users), `document_update`, `user_joined`, `user_left`, `typing_start`, `typing_stop`, `conflict`, and `error`. The client reconnects every two seconds after an unexpected disconnect; it authenticates and receives a fresh `sync_document` on reconnection.
