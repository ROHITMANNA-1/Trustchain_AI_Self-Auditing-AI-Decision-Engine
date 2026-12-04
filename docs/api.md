# TrustChain AI — REST API Reference (`/api/v1`)

Interactive OpenAPI (Swagger UI) documentation is served at `/docs` and ReDoc at `/redoc`.

## Authentication & Users
- `POST /api/v1/auth/register` — Register a new user and default organization.
- `POST /api/v1/auth/login` — Authenticate and receive JWT access token.
- `POST /api/v1/auth/logout` — Revoke/acknowledge logout.
- `GET /api/v1/users/me` — Retrieve authenticated user profile and organization role.

## Decisions & Evidence
- `POST /api/v1/decisions` — Create and evaluate a new decision with evidence, provenance, conflict detection, missing info, confidence, graph, and audit trail.
- `GET /api/v1/decisions` — List decisions (paginated, filterable by domain, category, confidence, search).
- `GET /api/v1/decisions/{decision_id}` — Retrieve full decision details.
- `GET /api/v1/decisions/{decision_id}/evidence` — List evidence, provenance, conflicts, and missing info for a decision.
- `GET /api/v1/decisions/{decision_id}/graph` — Retrieve NetworkX-generated nodes & edges for React Flow.
- `GET /api/v1/decisions/{decision_id}/audit` — Retrieve hash-chained audit events for a decision.
- `GET /api/v1/decisions/{decision_id}/audit/export` — Export audit trail as `json` or `pdf`.
- `POST /api/v1/decisions/{decision_id}/feedback` — Submit post-decision observed outcome and trigger error attribution.
- `POST /api/v1/decisions/{decision_id}/review` — Submit human reviewer decision/notes.

## Advanced AI & Policy Simulation
- `POST /api/v1/counterfactuals` — Rerun deterministic decision engine with modified inputs.
- `POST /api/v1/policies/simulate` — Test alternative policy thresholds without modifying active policies.
- `POST /api/v1/audit/verify` — Verify SHA-256 hash chain integrity across audit events.

## Analytics & Datasets
- `GET /api/v1/analytics/overview` — Real-time dashboard metrics.
- `GET /api/v1/analytics/calibration` — Calibration curve, Brier score, ECE (with minimum sample guards).
- `GET /api/v1/analytics/error-attribution` — Aggregated error attribution patterns and drift metrics.
- `GET /api/v1/datasets` — List registered real-world datasets and quality reports.
- `POST /api/v1/datasets/upload` — Upload and validate CSV/JSON/PDF/TXT evidence or dataset files.
- `GET /health` — Safe application and MySQL connectivity health check.
