# TrustChain AI

**Tagline:** *"AI Decisions You Can Actually Trust."*

TrustChain AI is an open-source, self-auditing AI Decision Intelligence and Governance Platform built from scratch. It converts opaque AI/ML predictions into traceable, evidence-backed, conflict-aware, uncertainty-quantified, and cryptographically hash-chained audit records persisted in MySQL 8.0+.

> **Disclaimer:** TrustChain AI is a decision-support and research demonstration platform, not a validated autonomous lending, insurance, or regulatory authority.

---

## Live Public Deployment

- **Live Web Application (Vercel):** https://trustchain-ai-self-auditing-ai-deci.vercel.app
- **Backend REST API (Render):** https://trustchain-ai-self-auditing-ai-decision.onrender.com
- **Interactive API Docs (Swagger UI):** https://trustchain-ai-self-auditing-ai-decision.onrender.com/docs
- **Health Check:** https://trustchain-ai-self-auditing-ai-decision.onrender.com/health

*(Note: The Render Free tier backend spins down after 15 minutes of inactivity; the first request after idle may take ~45–50 seconds to wake up.)*

---

## Key Capabilities

1. **Evidence-to-Decision Traceability:** Every decision links to extracted facts, source provenance, and transformation history.
2. **Contradiction-Aware Evaluation:** Deterministic conflict detection identifies numeric, categorical, date, status, and duplicate contradictions across sources.
3. **Missing Information Detection:** Domain-specific completeness checks block silent approvals when mandatory evidence is absent.
4. **Transparent Confidence & Uncertainty:** Multi-dimensional heuristic confidence scoring (configurable weights, never misrepresented as calibrated probability) plus calibration analytics (Brier score, ECE, reliability diagrams) when sufficient outcomes exist ($N \ge 30$).
5. **Interactive Evidence Graph:** Dynamic React Flow visualization backed by real NetworkX backend graph data.
6. **Tamper-Evident Audit Trail:** Versioned JSON & PDF audit exports with SHA-256 hash chaining and integrity verification.
7. **Outcome Feedback & Counterfactuals:** Post-decision outcome tracking, error attribution, counterfactual analysis, and policy simulation.

---

## Hackathon Demo Walkthrough (₹80,000 vs ₹45,000 Conflict Scenario)

1. Open https://trustchain-ai-self-auditing-ai-deci.vercel.app → click **Explore Live Demo** → **Register**.
2. Go to **New Decision** → click **Load ₹80k vs ₹45k Conflict Demo** → **Run Self-Auditing Decision Engine**.
3. Inspect the **REVIEW** decision triggered by the `43.8%` numeric contradiction on `monthly_income`.
4. Explore all **11 Decision Detail Tabs**: Overview, Evidence, Provenance, Conflicts, Missing Information, Confidence, **Evidence Graph**, Reasoning Trace, **Audit History** (SHA-256 verification + JSON/PDF export), **Outcome Feedback**, and **Counterfactual Analysis** (simulate resolving the conflict → flips to `APPROVE`).

---

## Target Domains

- **Domain A:** Financial Risk Assessment
- **Domain B:** Insurance Claims Assessment
- **Domain C:** General Enterprise Decision Intelligence

---

## Technology Stack

- **Frontend:** React, TypeScript, Vite, Tailwind CSS, Lucide React, Recharts, React Flow, React Router, TanStack Query, React Hook Form, Zod
- **Backend:** Python 3.11+, FastAPI, Pydantic, SQLAlchemy 2.0, Alembic, Pandas, NumPy, Scikit-learn, NetworkX, ReportLab, Pytest, HTTPX
- **Database:** MySQL 8.0+ (InnoDB, `utf8mb4`, PyMySQL, 20 normalized tables)
- **Real-World Data:** OpenML German Credit (`credit-g`, `data_id=31`, 1,000 records, 21 fields) in `datasets/real_world/`

---

## Documentation

- [System Architecture](docs/architecture.md)
- [Decision & Confidence Methodology](docs/methodology.md)
- [MySQL Database Schema](docs/database.md)
- [REST API Reference](docs/api.md)
- [Security & Governance](docs/security.md)
- [Deployment Guide](docs/deployment.md)
- [Project Status](PROJECT_STATUS.md)

---

## Local Quick Start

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
