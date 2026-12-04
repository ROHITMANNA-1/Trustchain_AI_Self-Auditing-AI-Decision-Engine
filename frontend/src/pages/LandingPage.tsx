import React from "react";
import { Link } from "react-router-dom";
import {
  ShieldCheck,
  GitBranch,
  AlertOctagon,
  Gauge,
  FileCheck2,
  RefreshCw,
  Lock,
  ArrowRight,
  Database,
} from "lucide-react";

export function LandingPage() {
  return (
    <div className="min-h-screen bg-[#070B14] text-slate-100">
      <header className="sticky top-0 z-30 border-b border-slate-800/80 bg-[#070B14]/85 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-2.5">
            <ShieldCheck className="h-6 w-6 text-cyan-400" />
            <span className="text-lg font-bold tracking-tight text-white">
              TrustChain <span className="text-cyan-400">AI</span>
            </span>
          </div>
          <div className="flex items-center gap-4">
            <a href="#how-it-works" className="text-sm text-slate-300 hover:text-white">
              How It Works
            </a>
            <Link to="/auth" className="text-sm font-medium text-slate-300 hover:text-white">
              Sign In
            </Link>
            <Link
              to="/auth"
              className="rounded-lg bg-cyan-500 px-4 py-2 text-sm font-semibold text-slate-950 hover:bg-cyan-400"
            >
              Explore Live Demo
            </Link>
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="mx-auto max-w-7xl px-6 py-24 text-center">
        <div className="mx-auto mb-6 inline-flex items-center gap-2 rounded-full border border-cyan-500/30 bg-cyan-500/10 px-4 py-1.5 text-xs font-medium text-cyan-300">
          Self-Auditing AI Decision Intelligence & Governance Platform
        </div>
        <h1 className="mx-auto max-w-4xl text-4xl font-bold tracking-tight text-white sm:text-6xl">
          AI Decisions You Can Actually Trust.
        </h1>
        <p className="mx-auto mt-6 max-w-2xl text-lg text-slate-400">
          Every decision comes with evidence, provenance, uncertainty, and an auditable trail.
        </p>
        <div className="mt-10 flex flex-wrap items-center justify-center gap-4">
          <Link
            to="/auth"
            className="inline-flex items-center gap-2 rounded-lg bg-cyan-500 px-6 py-3 text-sm font-semibold text-slate-950 hover:bg-cyan-400"
          >
            Explore Live Demo
            <ArrowRight className="h-4 w-4" />
          </Link>
          <a
            href="#how-it-works"
            className="inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-900/70 px-6 py-3 text-sm font-semibold text-slate-200 hover:bg-slate-800"
          >
            Discover How It Works
          </a>
        </div>
      </section>

      {/* Problem & Overview */}
      <section className="mx-auto max-w-7xl px-6 py-16">
        <div className="grid gap-8 rounded-2xl border border-slate-800 bg-[#0B1120] p-8 md:grid-cols-2">
          <div>
            <h2 className="text-2xl font-bold text-white">The Black-Box Decision Problem</h2>
            <p className="mt-3 text-sm leading-relaxed text-slate-400">
              Conventional AI systems output a bare label like <code className="text-cyan-300">APPROVE</code> without
              revealing which evidence was used, whether sources contradicted each other, what mandatory facts were
              missing, or how reliable the underlying data was.
            </p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-5 font-mono text-xs text-slate-300">
            <div className="text-amber-400">// Example Contradiction Caught by TrustChain AI</div>
            <div className="mt-2">Evidence A (Self-Declared): monthly_income = ₹80,000 [UNVERIFIED]</div>
            <div>Evidence B (Payslip PDF): monthly_income = ₹45,000 [UNVERIFIED]</div>
            <div className="mt-2 text-rose-400">→ CRITICAL CONFLICT (43.8% variance) → Decision: REVIEW</div>
          </div>
        </div>
      </section>

      {/* 7 Differentiators */}
      <section id="how-it-works" className="mx-auto max-w-7xl px-6 py-16">
        <h2 className="text-center text-3xl font-bold text-white">How TrustChain AI Works</h2>
        <div className="mt-12 grid gap-6 md:grid-cols-3">
          {[
            {
              icon: GitBranch,
              title: "Evidence-to-Decision Graph",
              desc: "Interactive React Flow lineage connecting Sources, Evidence, Conflicts, Policies, and Outcomes.",
            },
            {
              icon: AlertOctagon,
              title: "Deterministic Conflict Detection",
              desc: "Detects numeric, categorical, date, status, and duplicate contradictions before any approval.",
            },
            {
              icon: Gauge,
              title: "Transparent Confidence & Uncertainty",
              desc: "6-dimension heuristic scoring with explicit limitations, plus Brier/ECE calibration when N ≥ 30.",
            },
            {
              icon: FileCheck2,
              title: "SHA-256 Hash-Chained Audit Trail",
              desc: "Versioned JSON & PDF audit exports with tamper-evident hash chain verification.",
            },
            {
              icon: RefreshCw,
              title: "Outcome Feedback & Error Attribution",
              desc: "Compare predicted vs actual outcomes and attribute errors to incomplete or conflicting evidence.",
            },
            {
              icon: Lock,
              title: "Counterfactual & Policy Simulation",
              desc: "Rerun the deterministic engine with modified evidence or thresholds without altering history.",
            },
          ].map((item) => {
            const Icon = item.icon;
            return (
              <div key={item.title} className="rounded-xl border border-slate-800 bg-[#0B1120] p-6">
                <Icon className="h-6 w-6 text-cyan-400" />
                <h3 className="mt-4 text-lg font-semibold text-white">{item.title}</h3>
                <p className="mt-2 text-sm text-slate-400">{item.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Stack */}
      <section className="mx-auto max-w-7xl px-6 py-16 border-t border-slate-800/80">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3 text-sm text-slate-400">
            <Database className="h-4 w-4 text-cyan-400" />
            <span>Powered by FastAPI · MySQL 8.0+ InnoDB · SQLAlchemy 2.0 · React · TypeScript · React Flow</span>
          </div>
          <Link to="/auth" className="text-sm font-semibold text-cyan-400 hover:text-cyan-300">
            Launch Workspace →
          </Link>
        </div>
      </section>
    </div>
  );
}
