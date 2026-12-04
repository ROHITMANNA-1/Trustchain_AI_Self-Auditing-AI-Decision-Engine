import React from "react";
import { useQuery } from "@tanstack/react-query";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import { api } from "../services/api";

export function AnalyticsPage() {
  const { data: calibration } = useQuery({
    queryKey: ["analytics-calibration"],
    queryFn: api.analyticsCalibration,
  });

  const { data: errorAttr } = useQuery({
    queryKey: ["analytics-error-attribution"],
    queryFn: api.analyticsErrorAttribution,
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Calibration & Error Attribution Analytics</h1>
        <p className="text-xs text-slate-400">
          Statistical calibration (Brier score, ECE) requires at least 30 observed outcomes.
        </p>
      </div>

      <div className="rounded-xl border border-slate-800 bg-[#0B1120] p-6">
        <h2 className="text-sm font-semibold text-white mb-2">Confidence Calibration</h2>
        {!calibration?.sufficient_samples ? (
          <div className="rounded-lg border border-amber-500/30 bg-amber-500/5 p-4 text-xs text-amber-300">
            {calibration?.message || "Insufficient observed outcomes for calibration."}
          </div>
        ) : (
          <div className="space-y-4">
            <div className="flex gap-6 text-xs">
              <div>
                Brier Score: <strong className="text-cyan-400">{calibration.brier_score}</strong>
              </div>
              <div>
                ECE: <strong className="text-cyan-400">{calibration.ece_score}</strong>
              </div>
              <div>
                Sample Size: <strong className="text-white">{calibration.sample_size}</strong>
              </div>
            </div>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={calibration.reliability_bins}>
                  <XAxis dataKey="mean_predicted_confidence" stroke="#94a3b8" fontSize={11} />
                  <YAxis stroke="#94a3b8" fontSize={11} domain={[0, 1]} />
                  <Tooltip contentStyle={{ backgroundColor: "#0f172a", borderColor: "#1e293b", fontSize: 12 }} />
                  <Line type="monotone" dataKey="observed_accuracy" stroke="#06b6d4" strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}
      </div>

      <div className="rounded-xl border border-slate-800 bg-[#0B1120] p-6">
        <h2 className="text-sm font-semibold text-white mb-3">Error Attribution Breakdown</h2>
        {!errorAttr || errorAttr.total_attributions === 0 ? (
          <div className="text-xs text-slate-500">No error attributions recorded yet.</div>
        ) : (
          <div className="space-y-2 text-xs">
            {Object.entries(errorAttr.by_category || {}).map(([cat, count]) => (
              <div key={cat} className="flex items-center justify-between rounded bg-slate-900/60 px-3 py-2">
                <span className="font-mono text-slate-200">{cat}</span>
                <span className="font-semibold text-cyan-400">{String(count)}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
