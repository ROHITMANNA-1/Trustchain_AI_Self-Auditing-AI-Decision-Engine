# TrustChain AI

**Tagline:** *"AI Decisions You Can Actually Trust."*

TrustChain AI is an open-source, self-auditing AI Decision Intelligence and Governance Platform built from scratch. It converts opaque AI/ML predictions into traceable, evidence-backed, conflict-aware, uncertainty-quantified, and cryptographically hash-chained audit records persisted in MySQL 8.0+.

> **Disclaimer:** TrustChain AI is a decision-support and research demonstration platform, not a validated autonomous lending, insurance, or regulatory authority.

## Key Capabilities

1. **Evidence-to-Decision Traceability:** Every decision links to extracted facts, source provenance, and transformation history.
2. **Contradiction-Aware Evaluation:** Deterministic conflict detection identifies numeric, categorical, date, status, and duplicate contradictions across sources.
3. **Missing Information Detection:** Domain-specific completeness checks block silent approvals when mandatory evidence is absent.
4. **Transparent Confidence & Uncertainty:** Multi-dimensional heuristic confidence scoring (configurable weights, never misrepresented as calibrated probability) plus calibration analytics (Brier score, ECE, reliability diagrams) when sufficient outcomes exist.
5. **Interactive Evidence Graph:** Dynamic React Flow visualization backed by real backend graph data.
6. **Tamper-Evident Audit Trail:** Versioned JSON & PDF audit exports with SHA-256 hash chaining and integrity verification.
7. **Outcome Feedback & Error Attribution:** Post-decision outcome tracking, error attribution, counterfactual analysis, and policy simulation.

## Target Domains

- **Domain A:** Financial Risk Assessment
- **Domain B:** Insurance Claims Assessment
- **Domain C:** General Enterprise Decision Intelligence

## Technology Stack

- **Frontend:** React, TypeScript, Vite, Tailwind CSS, Lucide React, Recharts, React Flow, React Router, TanStack Query, React Hook Form, Zod
- **Backend:** Python 3.11+, FastAPI, Pydantic, SQLAlchemy 2.0, Alembic, Pandas, NumPy, Scikit-learn, NetworkX, Pytest, HTTPX
- **Database:** MySQL 8.0+ (InnoDB, utf8mb4, PyMySQL, JSON columns, foreign keys, transactions)

## Quick Start

See [docs/architecture.md](docs/architecture.md), [docs/database.md](docs/database.md), and [docs/deployment.md](docs/deployment.md) for full setup instructions.

1. Copy `.env.example` to `.env` and configure MySQL credentials and `SECRET_KEY`.
2. Initialize MySQL database `trustchain_ai` and run Alembic migrations:
   ```bash
   cd backend
   alembic upgrade head
   ```
3. Start the FastAPI backend:
   ```bash
   uvicorn app.main:app --reload
   ```
4. Start the React frontend:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
