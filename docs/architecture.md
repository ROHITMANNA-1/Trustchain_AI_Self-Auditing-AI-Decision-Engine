# TrustChain AI — System Architecture

## 1. High-Level Overview

TrustChain AI is designed as a modular, pipeline-driven decision intelligence and governance platform. Every decision flows through deterministic, inspectable stages before persistence in MySQL 8.0+.

```mermaid
flowchart TD
    UI[React + TypeScript Frontend] -->|REST / JSON + JWT| API[FastAPI Backend /api/v1]
    API --> VAL[Input Validation & Sanitization]
    VAL --> ING[Evidence Ingestion Engine: CSV, JSON, PDF, TXT, Manual]
    ING --> PROV[Source Provenance & Lineage]
    PROV --> NORM[Evidence Normalization]
    NORM --> CONF_DET[Deterministic Conflict Detection]
    CONF_DET --> MISS[Missing Information Engine]
    MISS --> POL[Versioned Policy Evaluation]
    POL --> DEC[Hybrid Decision Engine]
    DEC --> UNCERT[Confidence & Uncertainty Engine]
    UNCERT --> GRAPH[Evidence Graph Builder - NetworkX]
    GRAPH --> AUDIT[SHA-256 Hash-Chained Audit Trace]
    AUDIT --> DB[(MySQL 8.0+ InnoDB)]
    DB --> FB[Outcome Feedback & Error Attribution]
    FB --> CAL[Calibration & Drift Monitoring]
```

## 2. Backend Module Layout

- `app/core/`: Configuration (`pydantic-settings`), logging, rate limiting, security constants.
- `app/database/`: SQLAlchemy 2.0 engine, `SessionLocal`, connection pooling, MySQL `utf8mb4` setup.
- `app/models/`: 20 normalized InnoDB tables with foreign keys, indexes, and JSON columns.
- `app/schemas/`: Pydantic v2 request/response contracts.
- `app/security/`: Argon2/bcrypt password hashing, JWT tokens, RBAC (`ADMIN`, `ANALYST`, `REVIEWER`, `VIEWER`), organization isolation.
- `app/evidence_engine/`: Parsers for CSV, JSON, PDF (`pypdf`), TXT, and manual structured input.
- `app/provenance/`: Source classification, transformation lineage, verification state tracking.
- `app/conflict_detection/`: Numeric, categorical, date, status, and duplicate contradiction detectors.
- `app/decision_engine/`: Deterministic policy evaluator, missing information checker, hybrid decision synthesizer, counterfactual & policy simulator.
- `app/confidence/`: 6-dimension heuristic confidence scorer + Scikit-learn calibration (Brier, ECE, isotonic/Platt).
- `app/graph/`: NetworkX graph generator producing nodes & edges for React Flow.
- `app/audit/`: Versioned JSON audit builder, SHA-256 hash chaining, integrity verifier, ReportLab PDF exporter.
- `app/feedback/`: Outcome recording, error attribution classifier, historical performance updater.
- `app/analytics/`: Real-time aggregations, calibration curves, drift monitoring.

## 3. Frontend Architecture

- **Routing:** React Router v7 with public landing/auth routes and protected workspace routes.
- **State & Data:** TanStack Query for server state, React Hook Form + Zod for validated forms.
- **Visualizations:** React Flow for interactive evidence graphs; Recharts for confidence breakdowns, calibration curves, and analytics.
- **Design System:** Dark navy & charcoal foundation (`#070B14`, `#0F172A`), restrained cyan/blue accents (`#06B6D4`, `#3B82F6`), clean typography, accessible contrast.
