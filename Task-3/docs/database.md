# Database design

| Table | Purpose | Key constraints |
| --- | --- | --- |
| `users` | User accounts and password hashes | unique indexed email |
| `documents` | Current content and metadata | owner foreign key |
| `collaborators` | Per-document roles | unique document/user pair |
| `document_versions` | Immutable content snapshots | unique document/version number |

A user owns many documents; documents have many collaborators and versions. Foreign keys, uniqueness constraints and indexes will enforce these relationships.
