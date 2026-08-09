# Architecture

```text
React client -- REST --> FastAPI API <--> PostgreSQL
React client <--- WebSocket ---> FastAPI document rooms <--> other clients
```

- **REST:** registration, JWT login, documents, permissions, sharing and versions.
- **WebSockets:** authenticated connections, isolated per-document rooms, live edits, presence, cursors and typing events.
- **Database:** durable users, documents, collaborator roles and version snapshots.

## Collaboration flow

The editor loads a document through REST, then connects to `/ws/documents/{id}` using a JWT. The server validates the account and document role before joining a document-specific room. Valid events are broadcast only to that room. Debounced saves persist the current content and history.

## Synchronization strategy

The editor phase will use revisioned text operations. Each edit includes its base revision; the server serializes accepted operations and increments the revision before sharing it. This is a scoped OT-style strategy, with limitations documented for offline divergent editing; it is not a last-write-wins implementation.
