# TrustChain AI — Decision, Confidence, and Calibration Methodology

## 1. Hybrid Decision Engine

Decisions are never opaque. The engine evaluates:
1. **Mandatory Missing Information Check:** If any mandatory domain evidence is missing, the engine blocks `APPROVE` and `REJECT` and outputs `INSUFFICIENT_EVIDENCE` (or `REVIEW` if configured by policy).
2. **Conflict Severity Check:** Unresolved critical contradictions (e.g., conflicting income reports across sources exceeding threshold) prevent automated `APPROVE`/`REJECT` and route to `REVIEW` or `INSUFFICIENT_EVIDENCE`.
3. **Versioned Policy Rules:** Deterministic rules (`mandatory`, `warning`, `escalation`, `review`) are evaluated against normalized evidence. Every decision stores the exact `policy_version_id`.
4. **Statistical & ML Risk Indicators:** Optional explainable ML scoring (e.g., LogisticRegression / RandomForest trained on validated historical datasets) contributes a supporting indicator, never overriding deterministic policy constraints.

## 2. Heuristic Confidence Framework

Initial confidence is computed from six normalized (0–100) dimensions using configurable engineering defaults:

$$\text{Confidence} = 0.25 Q + 0.20 R + 0.15 C_{\text{comp}} + 0.15 C_{\text{cons}} + 0.15 P + 0.10 M$$

Where:
- $Q$: Evidence Quality
- $R$: Source Reliability
- $C_{\text{comp}}$: Evidence Completeness
- $C_{\text{cons}}$: Evidence Consistency (penalized by conflict severity)
- $P$: Policy Coverage
- $M$: Model Reliability

**Important:** This heuristic score is explicitly labeled `type: "heuristic"` and is **not** presented as a calibrated statistical probability.

### Confidence Categories
- **Very High:** 85–100
- **High:** 70–84.99
- **Moderate:** 50–69.99
- **Low:** 30–49.99
- **Insufficient:** 0–29.99

## 3. Outcome Feedback & Calibration

When sufficient observed outcomes ($N \ge 30$ minimum sample threshold) are recorded:
- **Brier Score** and **Expected Calibration Error (ECE)** are computed.
- **Isotonic Regression / Platt Scaling** calibration models are fit, versioned in `calibration_models`, and evaluated per domain.
- **Error Attribution** distinguishes measured error patterns (e.g., `incomplete_evidence`, `contradictory_evidence`, `unreliable_source`, `model_miscalibration`) from causal claims.
