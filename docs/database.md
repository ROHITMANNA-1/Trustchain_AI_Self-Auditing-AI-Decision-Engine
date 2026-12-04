# TrustChain AI — MySQL 8.0+ Database Architecture

## Overview

TrustChain AI uses **MySQL 8.0+** exclusively as its production database (`InnoDB`, `utf8mb4`, `utf8mb4_unicode_ci`), managed via SQLAlchemy 2.0, PyMySQL, and Alembic migrations.

## Connection String Format

```text
mysql+pymysql://USER:PASSWORD@HOST:3306/trustchain_ai?charset=utf8mb4
```

## Core Tables (20 Tables)

1. `users` — User accounts, Argon2/bcrypt password hashes, roles (`ADMIN`, `ANALYST`, `REVIEWER`, `VIEWER`).
2. `organizations` — Multi-tenant organization isolation.
3. `organization_members` — User-to-organization role memberships.
4. `decisions` — Core decision records (`APPROVE`, `REJECT`, `REVIEW`, `INSUFFICIENT_EVIDENCE`), domain, policy version, explanation.
5. `evidence` — Extracted facts, normalized values, verification status, supporting/conflicting flags.
6. `evidence_sources` — Source classification (`user_provided`, `uploaded_document`, `public_dataset`, `external_api`, `system_generated`, `independently_verified`) and reliability.
7. `evidence_relationships` — Directed graph edges (`SUPPORTS`, `CONTRADICTS`, `DERIVED_FROM`, `DEPENDS_ON`, `TRIGGERS`, `MISSING`, `VALIDATES`, `PREDICTS`).
8. `evidence_conflicts` — Detected contradictions, attribute names, normalized values, severity, resolution status.
9. `missing_information` — Domain completeness gaps, importance, decision impact, resolution status.
10. `policies` — Domain policy definitions.
11. `policy_versions` — Immutable versioned policy rules (JSON conditions, severity, action, effective date).
12. `confidence_assessments` — Overall score, 6 dimension scores, weights, positive/negative contributors, uncertainty notes.
13. `audit_events` — Append-only SHA-256 hash-chained audit log (`event_hash`, `previous_hash`, JSON payload).
14. `outcome_feedback` — Post-decision observed outcomes (`repaid`, `defaulted`, `valid`, `invalid`, `successful`, etc.).
15. `error_attributions` — Structured error patterns and contributing factors for incorrect predictions.
16. `calibration_models` — Versioned Platt/Isotonic calibration models, sample sizes, Brier/ECE metrics.
17. `dataset_registry` — Real-world dataset provenance, license, retrieval date, record/field counts, limitations.
18. `human_reviews` — Reviewer overrides, notes, and sign-offs.
19. `uploaded_files` — Secure metadata for ingested CSV/JSON/PDF/TXT files (checksum, size, storage path).
20. `model_versions` — ML/scoring model version metadata and training sample counts.
