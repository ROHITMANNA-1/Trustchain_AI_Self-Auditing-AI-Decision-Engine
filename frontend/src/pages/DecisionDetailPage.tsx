import React, { useState } from "react";
import { useParams } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import ReactFlow, { Background, Controls, MiniMap } from "reactflow";
import "reactflow/dist/style.css";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import { Download, ShieldCheck, RefreshCw } from "lucide-react";
import { api, getToken } from "../services/api";
import { StatusBadge } from "../components/Badge";

const TABS = [
  "Overview",
  "Evidence",
  "Provenance",
  "Conflicts",
  "Missing Information",
  "Confidence",
  "Evidence Graph",
  "Reasoning Trace",
  "Audit History",
  "Outcome Feedback",
  "Counterfactual Analysis",
] as const;

type TabType = (typeof TABS)[number];

export function DecisionDetailPage() {
  const { id } = useParams<{ id: string }>();
  const queryClient = useQueryClient();
  const [activeTab, setActiveTab] = useState<TabType>("Overview");
  const [selectedNode, setSelectedNode] = useState<any>(null);

  // Feedback form state
  const [observedOutcome, setObservedOutcome] = useState("repaid");
  const [feedbackNotes, setFeedbackNotes] = useState("");
  const [feedbackResult, setFeedbackResult] = useState<any>(null);

  // Counterfactual state
  const [resolveConflicts, setResolveConflicts] = useState(true);
  const [verifyAll, setVerifyAll] = useState(true);
  const [cfResult, setCfResult] = useState<any>(null);

  const { data: decision, isLoading } = useQuery({
    queryKey: ["decision", id],
    queryFn: () => api.getDecision(id!),
    enabled: Boolean(id),
  });

  const { data: graphData } = useQuery({
    queryKey: ["decision-graph", id],
    queryFn: () => api.getGraph(id!),
    enabled: Boolean(id) && activeTab === "Evidence Graph",
  });

  const { data: auditData, refetch: refetchAudit } = useQuery({
    queryKey: ["decision-audit", id],
    queryFn: () => api.getAudit(id!),
    enabled: Boolean(id) && activeTab === "Audit History",
  });

  if (isLoading || !decision) {
    return <div className="text-sm text-slate-400">Loading decision record...</div>;
  }

  const handleFeedbackSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await api.submitFeedback(decision.id, {
      observed_outcome: observedOutcome,
      notes: feedbackNotes,
    });
    setFeedbackResult(res);
    queryClient.invalidateQueries({ queryKey: ["decision", id] });
    queryClient.invalidateQueries({ queryKey: ["analytics-overview"] });
  };

  const handleCounterfactual = async () => {
    const res = await api.runCounterfactual({
      decision_id: decision.id,
      resolve_conflicts: resolveConflicts,
      verify_all_sources: verifyAll,
    });
    setCfResult(res);
  };

  const handleDownloadExport = async (fmt: "json" | "pdf") => {
    const url = api.exportAuditUrl(decision.id, fmt);
    const res = await fetch(url, { headers: { Authorization: `Bearer ${getToken()}` } });
    const blob = await res.blob();
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `trustchain-audit-${decision.id}.${fmt}`;
    a.click();
  };

  const confDims = decision.confidence
    ? [
        { name: "Quality", score: decision.confidence.evidence_quality },
        { name: "Reliability", score: decision.confidence.source_reliability },
        { name: "Completeness", score: decision.confidence.completeness },
        { name: "Consistency", score: decision.confidence.consistency },
        { name: "Policy Cov.", score: decision.confidence.policy_coverage },
        { name: "Model Rel.", score: decision.confidence.model_reliability },
      ]
    : [];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4 rounded-xl border border-slate-800 bg-[#0B1120] p-6">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-xl font-bold text-white">{decision.title}</h1>
            <StatusBadge label={decision.decision_category} />
          </div>
          <p className="mt-1 text-xs text-slate-400">
            ID: <span className="font-mono">{decision.id}</span> · Domain: {decision.domain} · Engine v
            {decision.engine_version}
          </p>
          <p className="mt-3 text-sm text-slate-200">{decision.explanation}</p>
        </div>
        {decision.confidence && (
          <div className="rounded-lg border border-slate-800 bg-slate-900/70 px-4 py-3 text-right">
            <div className="text-[11px] uppercase tracking-wider text-slate-400">Heuristic Confidence</div>
            <div className="text-2xl font-bold text-cyan-400">{decision.confidence.overall_score}/100</div>
            <div className="text-xs text-slate-300">{decision.confidence.confidence_category}</div>
          </div>
        )}
      </div>

      {/* 11 Tabs */}
      <div className="flex flex-wrap gap-1.5 border-b border-slate-800 pb-2">
        {TABS.map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`rounded-lg px-3 py-1.5 text-xs font-medium transition ${
              activeTab === tab
                ? "bg-cyan-500 text-slate-950 font-semibold"
                : "text-slate-400 hover:bg-slate-800 hover:text-slate-200"
            }`}
          >
            {tab}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <div className="rounded-xl border border-slate-800 bg-[#0B1120] p-6">
        {activeTab === "Overview" && (
          <div className="grid gap-6 md:grid-cols-2">
            <div>
              <h3 className="text-sm font-semibold text-white mb-3">Policy Rules Evaluated</h3>
              <div className="space-y-2">
                {decision.rules_triggered.map((r: any, i: number) => (
                  <div key={i} className="rounded-lg border border-slate-800 bg-slate-900/60 p-3 text-xs">
                    <div className="flex items-center justify-between font-medium text-white">
                      <span>{r.rule_name}</span>
                      <StatusBadge label={r.status} />
                    </div>
                    <p className="mt-1 text-slate-400">{r.detail}</p>
                  </div>
                ))}
              </div>
            </div>
            <div>
              <h3 className="text-sm font-semibold text-white mb-3">Summary Counters</h3>
              <ul className="space-y-2 text-xs text-slate-300">
                <li>Evidence Items: {decision.evidence.length}</li>
                <li>Conflicts Detected: {decision.conflicts.length}</li>
                <li>Missing Information Fields: {decision.missing_information.length}</li>
                <li>Confidence Type: {decision.confidence?.score_type || "heuristic"}</li>
              </ul>
            </div>
          </div>
        )}

        {activeTab === "Evidence" && (
          <div className="space-y-3">
            {decision.evidence.map((ev) => (
              <div key={ev.id} className="rounded-lg border border-slate-800 bg-slate-900/50 p-4 text-xs">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="font-mono font-semibold text-cyan-300">
                    {ev.attribute_key} = {ev.normalized_value}
                  </span>
                  <div className="flex items-center gap-2">
                    <StatusBadge label={ev.verification_status} />
                    <StatusBadge label={ev.supporting_or_conflicting} />
                  </div>
                </div>
                <p className="mt-2 text-slate-300">{ev.evidence_content}</p>
                <div className="mt-2 text-slate-500">
                  Source: {ev.source_name} ({ev.source_type}) · Reliability: {ev.reliability_score}/100
                </div>
              </div>
            ))}
          </div>
        )}

        {activeTab === "Provenance" && (
          <div className="space-y-4">
            {decision.evidence.map((ev) => (
              <div key={ev.id} className="rounded-lg border border-slate-800 bg-slate-950/60 p-4 text-xs">
                <div className="font-semibold text-white">
                  {ev.attribute_key} ← {ev.source_name}
                </div>
                <pre className="mt-2 overflow-x-auto text-[11px] text-slate-300">
                  {JSON.stringify(ev.provenance_metadata, null, 2)}
                </pre>
              </div>
            ))}
          </div>
        )}

        {activeTab === "Conflicts" && (
          <div className="space-y-3">
            {decision.conflicts.length === 0 ? (
              <div className="text-xs text-emerald-300">No contradictions detected across evidence items.</div>
            ) : (
              decision.conflicts.map((c) => (
                <div key={c.id} className="rounded-lg border border-rose-500/30 bg-rose-500/5 p-4 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-white">
                      {c.attribute_key} ({c.conflict_type})
                    </span>
                    <StatusBadge label={c.severity} />
                  </div>
                  <p className="mt-2 text-slate-200">{c.explanation}</p>
                  <p className="mt-1 text-amber-300">{c.decision_impact}</p>
                </div>
              ))
            )}
          </div>
        )}

        {activeTab === "Missing Information" && (
          <div className="space-y-3">
            {decision.missing_information.length === 0 ? (
              <div className="text-xs text-emerald-300">All domain evidence requirements satisfied.</div>
            ) : (
              decision.missing_information.map((m) => (
                <div key={m.id} className="rounded-lg border border-amber-500/30 bg-amber-500/5 p-4 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="font-mono font-semibold text-white">{m.field_name}</span>
                    <StatusBadge label={m.importance} />
                  </div>
                  <p className="mt-1 text-slate-300">{m.reason}</p>
                  <p className="mt-1 text-slate-400">Expected: {m.expected_evidence}</p>
                  <p className="mt-1 text-amber-300">Impact: {m.decision_impact}</p>
                </div>
              ))
            )}
          </div>
        )}

        {activeTab === "Confidence" && decision.confidence && (
          <div className="space-y-6">
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={confDims}>
                  <XAxis dataKey="name" stroke="#94a3b8" fontSize={11} />
                  <YAxis domain={[0, 100]} stroke="#94a3b8" fontSize={11} />
                  <Tooltip contentStyle={{ backgroundColor: "#0f172a", borderColor: "#1e293b", fontSize: 12 }} />
                  <Bar dataKey="score" fill="#06b6d4" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <div className="grid gap-4 md:grid-cols-2 text-xs">
              <div className="rounded-lg border border-slate-800 p-4">
                <div className="font-semibold text-emerald-300 mb-2">Positive Contributors</div>
                <ul className="list-disc pl-4 space-y-1 text-slate-300">
                  {decision.confidence.positive_contributors.map((p, i) => (
                    <li key={i}>{p}</li>
                  ))}
                </ul>
              </div>
              <div className="rounded-lg border border-slate-800 p-4">
                <div className="font-semibold text-rose-300 mb-2">Negative & Uncertainty Factors</div>
                <ul className="list-disc pl-4 space-y-1 text-slate-300">
                  {[...decision.confidence.negative_contributors, ...decision.confidence.uncertainty_factors].map(
                    (n, i) => (
                      <li key={i}>{n}</li>
                    )
                  )}
                </ul>
              </div>
            </div>
            <p className="text-xs text-amber-300/90">{decision.confidence.limitations}</p>
          </div>
        )}

        {activeTab === "Evidence Graph" && (
          <div className="grid gap-4 lg:grid-cols-4">
            <div className="lg:col-span-3 h-[460px] rounded-xl border border-slate-800 bg-[#070B14]">
              {graphData ? (
                <ReactFlow
                  nodes={graphData.nodes}
                  edges={graphData.edges}
                  onNodeClick={(_, node) => setSelectedNode(node)}
                  fitView
                >
                  <Background color="#1e293b" gap={16} />
                  <Controls />
                  <MiniMap nodeColor="#06b6d4" maskColor="rgba(7,11,20,0.75)" />
                </ReactFlow>
              ) : (
                <div className="flex h-full items-center justify-center text-xs text-slate-500">
                  Loading interactive evidence graph...
                </div>
              )}
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-xs">
              <div className="font-semibold text-white mb-2">Node Inspector</div>
              {selectedNode ? (
                <pre className="overflow-x-auto text-[11px] text-slate-300">
                  {JSON.stringify(selectedNode.data, null, 2)}
                </pre>
              ) : (
                <p className="text-slate-400">Click any node in the graph to inspect provenance and attributes.</p>
              )}
            </div>
          </div>
        )}

        {activeTab === "Reasoning Trace" && (
          <div className="space-y-3">
            {decision.reasoning_trace.map((step: any, i: number) => (
              <div key={i} className="flex items-start gap-3 rounded-lg border border-slate-800 bg-slate-900/50 p-3 text-xs">
                <span className="rounded bg-cyan-500/15 px-2 py-0.5 font-mono text-cyan-300">#{i + 1}</span>
                <div>
                  <div className="font-semibold text-white">{step.stage}</div>
                  <div className="text-slate-300">{step.summary}</div>
                </div>
              </div>
            ))}
          </div>
        )}

        {activeTab === "Audit History" && (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-2 text-xs">
                <ShieldCheck className="h-4 w-4 text-cyan-400" />
                <span>
                  Chain Integrity:{" "}
                  <strong className={auditData?.integrity_verification?.valid ? "text-emerald-400" : "text-rose-400"}>
                    {auditData?.integrity_verification?.valid ? "VERIFIED INTACT" : "TAMPERING DETECTED"}
                  </strong>
                </span>
              </div>
              <div className="flex gap-2">
                <button
                  onClick={() => refetchAudit()}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 px-3 py-1.5 text-xs text-slate-200 hover:bg-slate-800"
                >
                  <RefreshCw className="h-3.5 w-3.5" /> Re-verify Hash Chain
                </button>
                <button
                  onClick={() => handleDownloadExport("json")}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 px-3 py-1.5 text-xs text-slate-200 hover:bg-slate-800"
                >
                  <Download className="h-3.5 w-3.5" /> Export JSON
                </button>
                <button
                  onClick={() => handleDownloadExport("pdf")}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-cyan-500 px-3 py-1.5 text-xs font-semibold text-slate-950 hover:bg-cyan-400"
                >
                  <Download className="h-3.5 w-3.5" /> Export PDF
                </button>
              </div>
            </div>
            {auditData && (
              <pre className="max-h-96 overflow-auto rounded-lg border border-slate-800 bg-slate-950 p-4 text-[11px] text-slate-300">
                {JSON.stringify(auditData.audit_record, null, 2)}
              </pre>
            )}
          </div>
        )}

        {activeTab === "Outcome Feedback" && (
          <div className="space-y-4">
            <form onSubmit={handleFeedbackSubmit} className="grid gap-4 md:grid-cols-3">
              <select
                value={observedOutcome}
                onChange={(e) => setObservedOutcome(e.target.value)}
                className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-xs text-white"
              >
                <option value="repaid">Financial: Repaid</option>
                <option value="defaulted">Financial: Defaulted</option>
                <option value="valid">Insurance: Valid Claim</option>
                <option value="invalid">Insurance: Invalid Claim</option>
                <option value="successful">Enterprise: Successful</option>
                <option value="unsuccessful">Enterprise: Unsuccessful</option>
              </select>
              <input
                value={feedbackNotes}
                onChange={(e) => setFeedbackNotes(e.target.value)}
                placeholder="Outcome observation notes..."
                className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-xs text-white"
              />
              <button
                type="submit"
                className="rounded-lg bg-cyan-500 px-4 py-2 text-xs font-semibold text-slate-950 hover:bg-cyan-400"
              >
                Record Observed Outcome
              </button>
            </form>
            {feedbackResult && (
              <pre className="rounded-lg border border-slate-800 bg-slate-950 p-4 text-xs text-slate-300">
                {JSON.stringify(feedbackResult, null, 2)}
              </pre>
            )}
          </div>
        )}

        {activeTab === "Counterfactual Analysis" && (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center gap-6 text-xs">
              <label className="flex items-center gap-2 text-slate-300">
                <input
                  type="checkbox"
                  checked={resolveConflicts}
                  onChange={(e) => setResolveConflicts(e.target.checked)}
                />
                Resolve conflicting evidence (keep highest-reliability source)
              </label>
              <label className="flex items-center gap-2 text-slate-300">
                <input type="checkbox" checked={verifyAll} onChange={(e) => setVerifyAll(e.target.checked)} />
                Treat all sources as independently verified
              </label>
              <button
                onClick={handleCounterfactual}
                className="rounded-lg bg-cyan-500 px-4 py-2 text-xs font-semibold text-slate-950 hover:bg-cyan-400"
              >
                Run Counterfactual Simulation
              </button>
            </div>
            {cfResult && (
              <div className="grid gap-4 md:grid-cols-2 text-xs">
                <div className="rounded-lg border border-slate-800 bg-slate-900/60 p-4">
                  <div className="font-semibold text-slate-400 mb-2">Original Decision</div>
                  <StatusBadge label={cfResult.original.decision_category} />
                  <div className="mt-2 text-white">Confidence: {cfResult.original.confidence_score}/100</div>
                  <p className="mt-1 text-slate-400">{cfResult.original.explanation}</p>
                </div>
                <div className="rounded-lg border border-cyan-500/30 bg-cyan-500/5 p-4">
                  <div className="font-semibold text-cyan-300 mb-2">Counterfactual Result (Hypothetical)</div>
                  <StatusBadge label={cfResult.counterfactual.decision_category} />
                  <div className="mt-2 text-white">
                    Confidence: {cfResult.counterfactual.confidence.overall_score}/100
                  </div>
                  <p className="mt-1 text-slate-300">{cfResult.counterfactual.explanation}</p>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
