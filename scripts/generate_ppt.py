"""Generate the TrustChain AI PowerPoint deck matching the exact 5-section + AI Track Checklist format."""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

OUT_PATH = Path(__file__).resolve().parent.parent / "TrustChain_AI_Presentation.pptx"

BG_DARK = RGBColor(7, 11, 20)        # #070B14
CARD_BG = RGBColor(15, 23, 42)       # #0F172A
CARD_BORDER = RGBColor(30, 41, 59)   # #1E293B
CYAN = RGBColor(6, 182, 212)         # #06B6D4
TEXT_WHITE = RGBColor(241, 245, 249) # #F1F5F9
TEXT_MUTED = RGBColor(148, 163, 184) # #94A3B8
EMERALD = RGBColor(52, 211, 153)     # #34D399
AMBER = RGBColor(251, 191, 36)       # #FBBF24


def set_bg(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG_DARK


def add_header(slide, num: str, title: str, subtitle: str = ""):
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.35), Inches(12.0), Inches(0.95))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = f"{num}   {title}"
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = TEXT_WHITE
    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.size = Pt(13)
        p2.font.color.rgb = CYAN
        p2.space_before = Pt(3)


def add_footer(slide, page_num: int):
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(7.08), Inches(12.0), Inches(0.28))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = f"TrustChain AI (SNH-AI-05) · AI Track   |   Slide {page_num} / 6"
    p.font.size = Pt(10)
    p.font.color.rgb = TEXT_MUTED


def add_card(slide, left, top, width, height, title: str, bullets: list[str], title_color=CYAN, font_size=13):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = CARD_BG
    shape.line.color.rgb = CARD_BORDER
    shape.line.width = Pt(1.2)

    tb = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.16), Inches(width - 0.44), Inches(height - 0.32))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = title_color

    for b in bullets:
        bp = tf.add_paragraph()
        bp.text = f"• {b}"
        bp.font.size = Pt(font_size)
        bp.font.color.rgb = TEXT_WHITE
        bp.space_before = Pt(6)


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # SLIDE 1: 01 Basic Information
    s1 = prs.slides.add_slide(blank)
    set_bg(s1)
    add_header(s1, "01", "Basic Information", "TrustChain AI — Self-Auditing AI Decision Engine")
    add_card(
        s1, 0.7, 1.65, 11.9, 2.7,
        "Team & Project Details",
        [
            "Full Name: Rohit Manna",
            "Track Name: AI",
            "Project ID: SNH-AI-05",
            "Project Title: TrustChain AI — Self-Auditing AI Decision Engine",
        ],
        font_size=16,
    )
    add_card(
        s1, 0.7, 4.6, 11.9, 2.1,
        "Live Public Links",
        [
            "Live Web App (Vercel): https://trustchain-ai-self-auditing-ai-deci.vercel.app",
            "Backend API (Render): https://trustchain-ai-self-auditing-ai-decision.onrender.com/docs",
            "GitHub Repo: https://github.com/ROHITMANNA-1/Trustchain_AI_Self-Auditing-AI-Decision-Engine",
        ],
        title_color=EMERALD,
        font_size=13,
    )
    add_footer(s1, 1)

    # SLIDE 2: 02 Problem & Context
    s2 = prs.slides.add_slide(blank)
    set_bg(s2)
    add_header(s2, "02", "Problem & Context", "Why black-box AI decisions fail governance and accountability")
    add_card(s2, 0.7, 1.55, 5.8, 2.5, "Problem Statement", [
        "Conventional AI outputs bare labels (e.g., APPROVE) without revealing used evidence, source provenance, contradictions, missing data, or uncertainty.",
        "Decisions cannot be independently audited, reproduced, or attributed when outcomes fail.",
    ])
    add_card(s2, 6.8, 1.55, 5.8, 2.5, "Target Users / Stakeholders", [
        "Risk Analysts & Underwriters (Financial & Insurance)",
        "Compliance, Governance & Audit Officers",
        "Enterprise Decision Owners & ML Engineering Teams",
    ], title_color=EMERALD)
    add_card(s2, 0.7, 4.3, 5.8, 2.5, "Why This Problem Matters", [
        "High-stakes domains require explainability, source verification, and tamper-evident accountability.",
        "Silent contradictions (e.g., ₹80,000 vs ₹45,000 income) cause costly errors and regulatory risk.",
    ], title_color=AMBER)
    add_card(s2, 6.8, 4.3, 5.8, 2.5, "Mapped Hackathon Challenge", [
        "SNH-AI-05: Build a Self-Auditing AI Decision Engine with MySQL 8.0+, real-world data, and public deployment.",
        "Supports Financial Risk, Insurance Claims, and Enterprise Decision Intelligence.",
    ])
    add_footer(s2, 2)

    # SLIDE 3: 03 Solution Overview
    s3 = prs.slides.add_slide(blank)
    set_bg(s3)
    add_header(s3, "03", "Solution Overview", "End-to-end deterministic decision, graph, and SHA-256 audit pipeline")
    add_card(s3, 0.7, 1.55, 11.9, 1.7, "Solution Architecture / Workflow Diagram", [
        "User Input / File Upload (CSV, JSON, PDF, TXT) → Provenance & Normalization → Conflict Detection → Missing Info Check",
        "→ Versioned Policy & Hybrid Decision Engine → 6-Dim Confidence → NetworkX Evidence Graph → SHA-256 Audit → MySQL 8.0+",
        "→ Post-Decision Outcome Feedback → Error Attribution & Calibration Monitoring",
    ], font_size=13)
    add_card(s3, 0.7, 3.5, 5.8, 3.3, "Key Technologies / Frameworks Leveraged", [
        "Frontend: React, TypeScript, Vite, Tailwind CSS, React Flow, Recharts, TanStack Query",
        "Backend: FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, ReportLab",
        "AI / Graph: Scikit-learn, Pandas, NumPy, NetworkX",
        "Database & Hosting: MySQL 8.0+ (Filess.io), Render, Vercel",
    ], title_color=EMERALD)
    add_card(s3, 6.8, 3.5, 5.8, 3.3, "What Was Built During the Hackathon", [
        "20-table MySQL 8.0+ InnoDB schema & Alembic migrations",
        "Multi-format ingestion, conflict, missing-info & confidence engines",
        "11-tab Decision Inspector with live React Flow Evidence Graph",
        "SHA-256 hash-chained audit verification, JSON/PDF export & Counterfactuals",
    ])
    add_footer(s3, 3)

    # SLIDE 4: 04 Track-specific guidance (AI)
    s4 = prs.slides.add_slide(blank)
    set_bg(s4)
    add_header(s4, "04", "Track-Specific Guidance (AI)", "Hybrid deterministic + explainable statistical AI governance")
    add_card(s4, 0.7, 1.6, 11.9, 2.2, "AI Approach", [
        "Hybrid Decision Intelligence: Deterministic policy & contradiction-detection engine combined with multi-dimensional uncertainty quantification, NetworkX graph reasoning, and Scikit-learn post-hoc calibration (Isotonic Regression / Brier / ECE).",
        "Core engine operates 100% deterministically without paid external LLM APIs (optional LLM extraction is schema-validated and never overrides deterministic policies or confidence scores).",
    ], font_size=14)
    add_card(s4, 0.7, 4.05, 11.9, 2.75, "AI-Powered Components", [
        "Evidence & Provenance Engine: Extracts structured facts from CSV/JSON/PDF/TXT while preserving untrusted origin status.",
        "Conflict & Missing Info Detectors: Detects numeric, categorical, date & status contradictions and mandatory evidence gaps.",
        "6-Dimension Confidence & Calibration Engine: Weighted heuristic scoring with safeguards + Brier/ECE calibration (N >= 30).",
        "Counterfactual Simulator & Error Attribution: Reruns deterministic engine on modified inputs and attributes outcome errors.",
    ], title_color=EMERALD, font_size=13)
    add_footer(s4, 4)

    # SLIDE 5: 05 Impact & Demo Summary
    s5 = prs.slides.add_slide(blank)
    set_bg(s5)
    add_header(s5, "05", "Impact & Demo Summary", "Measurable governance value and live ₹80,000 vs ₹45,000 demo")
    add_card(s5, 0.7, 1.55, 5.8, 2.5, "Expected Impact / Value", [
        "Eliminates silent black-box approvals when evidence is missing or contradictory.",
        "Cuts manual audit preparation via instant JSON/PDF hash-chained reports.",
        "Reusable across Financial Risk, Insurance Claims, and Enterprise workflows.",
    ], title_color=EMERALD)
    add_card(s5, 6.8, 1.55, 5.8, 2.5, "Key Differentiators / Innovation", [
        "7 integrated capabilities in one workflow (not disconnected mockups).",
        "Honest uncertainty: heuristic scores never disguised as calibrated probabilities.",
        "Tamper-evident SHA-256 audit chain + live Counterfactual simulation.",
    ])
    add_card(s5, 0.7, 4.3, 11.9, 2.5, "Demo Flow Overview (What the Jury Should Notice)", [
        "1. Load ₹80,000 vs ₹45,000 monthly income demo → Engine detects CRITICAL 43.8% conflict → routes to REVIEW.",
        "2. Inspect 6-dimension Confidence chart, Missing Info, and interactive React Flow Evidence Graph (12 nodes, 12 edges).",
        "3. Verify SHA-256 Audit Chain intact & export JSON/PDF → Run Counterfactual (conflict resolved) → flips to APPROVE.",
        "4. Record Outcome Feedback ('defaulted') → generates structured Error Attributions persisted in MySQL 8.0+.",
    ], title_color=AMBER)
    add_footer(s5, 5)

    # SLIDE 6: AI Track Checklist
    s6 = prs.slides.add_slide(blank)
    set_bg(s6)
    add_header(s6, "06", "AI Track Checklist", "Verified technical specifications and benchmarks")
    add_card(s6, 0.7, 1.55, 5.8, 5.25, "Models, Data & Training", [
        "Models used: Deterministic Policy/Conflict Engine v1.0.0, Scikit-learn IsotonicRegression (calibration), NetworkX DiGraph",
        "Model/provider: Local Scikit-learn / NumPy / Pandas / NetworkX (no external paid LLM required)",
        "Dataset(s): OpenML German Credit (credit-g, data_id=31, 1,000 records, 21 fields) + uploaded CSV/JSON/PDF/TXT",
        "Fine-tuning details: N/A (deterministic rule evaluation + post-hoc isotonic calibration when N >= 30)",
        "Training time: < 1s for isotonic calibration fit; 0s for deterministic engine",
    ], font_size=12)
    add_card(s6, 6.8, 1.55, 5.8, 5.25, "Tokens, Latency, Compute & Pipeline", [
        "Token usage (2–3 scenarios): 0 tokens (deterministic core eliminates LLM token cost & hallucination)",
        "End-to-end latency: ~150–400 ms per evaluation (warm); ~45–50s Render Free cold start",
        "GPU used + VRAM/memory: CPU-only (< 250 MB RAM; no GPU required)",
        "Embedding / Vector DB details: N/A (relational + JSON + NetworkX graph stored in MySQL 8.0+ InnoDB)",
        "Pipeline details: Ingestion → Provenance → Conflict & Missing Info → Policy Engine → Confidence → Graph → SHA-256 Audit → Attribution",
    ], title_color=EMERALD, font_size=12)
    add_footer(s6, 6)

    prs.save(OUT_PATH)
    print(f"Presentation saved to: {OUT_PATH}")


if __name__ == "__main__":
    main()
