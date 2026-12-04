import React from "react";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from "recharts";
import { api } from "../services/api";
import { StatusBadge } from "../components/Badge";

export function DashboardPage() {
  const { data, isLoading, error } = useQuery({
    queryKey: ["analytics-overview"],
    queryFn: api.analyticsOverview,
  });

  if (isLoading) {
    return <div className="text-sm text-slate-400">Loading real-time governance metrics...</div>;
  }
  if (error || !data) {
    return <div className="text-sm text-rose-400">Failed to load dashboard metrics.</div>;
  }

  const distData = Object.entries(data.decision_distribution || {}).map(([name, value]) => ({
    name,
    value,
  }));

  const cards = [
    { label: "Total Decisions", value: data.total_decisions },
    { label: "Pending Reviews", value: data.pending_reviews },
    {
      label: "Avg Heuristic Confidence",
      value: data.average_heuristic_confidence !== null ? `${data.average_heuristic_confidence}/100` : "N/A",
    },
    { label: "Conflicts Detected", value: data.conflicts_detected },
    { label: "Missing Evidence Cases", value: data.missing_evidence_cases },
    { label: "Feedback Records", value: data.feedback_records },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Governance Dashboard</h1>
          <p className="text-xs text-slate-400">Live metrics computed from MySQL decision & audit records.</p>
        </div>
        <Link
          to="/decisions/new"
          className="rounded-lg bg-cyan-500 px-4 py-2 text-xs font-semibold text-slate-950 hover:bg-cyan-400"
        >
          + New Decision Evaluation
        </Link>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {cards.map((c) => (
          <div key={c.label} className="rounded-xl border border-slate-800 bg-[#0B1120] p-5">
            <div className="text-xs font-medium text-slate-400">{c.label}</div>
            <div className="mt-2 text-2xl font-bold text-white">{c.value}</div>
          </div>
        ))}
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-slate-800 bg-[#0B1120] p-6">
          <h2 className="mb-4 text-sm font-semibold text-white">Decision Distribution</h2>
          {data.total_decisions === 0 ? (
            <div className="py-12 text-center text-xs text-slate-500">
              No decisions evaluated yet. Create your first decision to populate real metrics.
            </div>
          ) : (
            <div className="h-60">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={distData}>
                  <XAxis dataKey="name" stroke="#94a3b8" fontSize={11} />
                  <YAxis stroke="#94a3b8" fontSize={11} allowDecimals={false} />
                  <Tooltip
                    contentStyle={{ backgroundColor: "#0f172a", borderColor: "#1e293b", fontSize: 12 }}
                  />
                  <Bar dataKey="value" radius={[6, 6, 0, 0]}>
                    {distData.map((_, idx) => (
                      <Cell key={idx} fill="#06b6d4" />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <div className="rounded-xl border border-slate-800 bg-[#0B1120] p-6">
          <h2 className="mb-4 text-sm font-semibold text-white">Recent Decision Activity</h2>
          {(!data.recent_decisions || data.recent_decisions.length === 0) ? (
            <div className="py-12 text-center text-xs text-slate-500">No recent decisions recorded.</div>
          ) : (
            <div className="space-y-3">
              {data.recent_decisions.map((d: any) => (
                <Link
                  key={d.id}
                  to={`/decisions/${d.id}`}
                  className="flex items-center justify-between rounded-lg border border-slate-800/80 bg-slate-900/50 p-3 hover:border-cyan-500/40"
                >
                  <div>
                    <div className="text-sm font-medium text-white">{d.title}</div>
                    <div className="text-xs text-slate-400">
                      {d.domain} · {d.confidence_score !== null ? `Confidence ${d.confidence_score}/100` : ""}
                    </div>
                  </div>
                  <StatusBadge label={d.decision_category} />
                </Link>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
