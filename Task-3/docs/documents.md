# Documents and permissions

The document API now supports creation, listing, reading, revision-checked updates, deletion, sharing, version listing, and owner-only restoration.

Owners can manage their documents and collaborators. Editors can read and update shared documents. Viewers can read but cannot update. These checks run in FastAPI before database changes, so hiding UI buttons cannot bypass permissions.

Every content update increments `revision` and writes a `document_versions` snapshot. Clients should send `expected_revision`; a stale edit receives HTTP 409 and must synchronize before retrying. This is the REST conflict safeguard that the WebSocket synchronization layer will extend.
