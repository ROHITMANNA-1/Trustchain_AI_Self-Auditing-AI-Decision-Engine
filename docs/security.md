# TrustChain AI — Security & Governance

## Authentication & Authorization
- Passwords hashed with **bcrypt** (via `passlib`).
- Stateless **JWT** bearer authentication with configurable expiration.
- **RBAC Roles:** `ADMIN`, `ANALYST`, `REVIEWER`, `VIEWER`.
- **Organization Isolation:** Every decision, evidence item, uploaded file, and audit event is scoped to `organization_id` and verified on every request.

## Input & File Security
- Strict Pydantic v2 schema validation on all API payloads.
- File upload validation: extension allowlist (`.csv`, `.json`, `.pdf`, `.txt`), MIME/magic-byte sanity checks, configurable size limit (`MAX_UPLOAD_SIZE_MB=10`), and SHA-256 checksums.
- Uploaded documents are treated as **untrusted data** — never executed or trusted as verified evidence automatically.
- Parameterized SQLAlchemy 2.0 queries prevent SQL injection.
- Rate limiting via `slowapi` and strict CORS origin allowlisting.

## Audit Integrity Limitations
- Audit events use SHA-256 hash chaining (`event_hash = SHA256(previous_hash + canonical_payload)`).
- Verification detects unauthorized modifications to stored event payloads or broken chain links.
- **Honest Limitation:** Hash chaining in a single database provides tamper-evidence, not absolute tamper-proofing against a compromised DBA with full write access to all rows unless external anchoring is added.
