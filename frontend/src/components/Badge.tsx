import React from "react";

const CATEGORY_STYLES: Record<string, string> = {
  APPROVE: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  REJECT: "bg-rose-500/15 text-rose-300 border-rose-500/30",
  REVIEW: "bg-amber-500/15 text-amber-300 border-amber-500/30",
  INSUFFICIENT_EVIDENCE: "bg-slate-500/20 text-slate-300 border-slate-500/40",
  CRITICAL: "bg-rose-500/15 text-rose-300 border-rose-500/30",
  HIGH: "bg-orange-500/15 text-orange-300 border-orange-500/30",
  MEDIUM: "bg-amber-500/15 text-amber-300 border-amber-500/30",
  LOW: "bg-cyan-500/15 text-cyan-300 border-cyan-500/30",
  VERIFIED: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  UNVERIFIED: "bg-slate-700/50 text-slate-300 border-slate-600",
};

export function StatusBadge({ label }: { label: string }) {
  const cls = CATEGORY_STYLES[label] || "bg-cyan-500/10 text-cyan-300 border-cyan-500/25";
  return (
    <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${cls}`}>
      {label}
    </span>
  );
}
