import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { ShieldCheck, Search } from "lucide-react";
import { api } from "../services/api";
import { StatusBadge } from "../components/Badge";

export function AuditExplorerPage() {
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("");
  const [verifyMsg, setVerifyMsg] = useState<string | null>(null);

  const { data: decisions = [], isLoading } = useQuery({
    queryKey: ["decisions", search, category],
    queryFn: () => api.listDecisions({ search: search || undefined, category: category || undefined }),
  });

  const handleVerifyAll = async () => {
    const res: any = await api.verifyAudit();
    setVerifyMsg(
      res.valid
        ? `All ${res.decisions_checked} decision audit chains verified intact.`
        : `Tampering detected in audit chains!`
    );
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">Audit Explorer</h1>
          <p className="text-xs text-slate-400">Search decisions, verify SHA-256 hash chains, and export audit trails.</p>
        </div>
        <button
          onClick={handleVerifyAll}
          className="inline-flex items-center gap-2 rounded-lg border border-cyan-500/40 bg-cyan-500/10 px-4 py-2 text-xs font-semibold text-cyan-300 hover:bg-cyan-500/20"
        >
          <ShieldCheck className="h-4 w-4" /> Verify All Audit Chains
        </button>
      </div>

      {verifyMsg && (
        <div className="rounded-lg border border-cyan-500/30 bg-cyan-500/10 p-3 text-xs text-cyan-200">{verifyMsg}</div>
      )}

      <div className="flex flex-wrap gap-3">
        <div className="relative flex-1 min-w-[220px]">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search decision title..."
            className="w-full rounded-lg border border-slate-800 bg-[#0B1120] pl-9 pr-3 py-2 text-xs text-white"
          />
        </div>
        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="rounded-lg border border-slate-800 bg-[#0B1120] px-3 py-2 text-xs text-white"
        >
          <option value="">All Categories</option>
          <option value="APPROVE">APPROVE</option>
          <option value="REJECT">REJECT</option>
          <option value="REVIEW">REVIEW</option>
          <option value="INSUFFICIENT_EVIDENCE">INSUFFICIENT_EVIDENCE</option>
        </select>
      </div>

      <div className="overflow-hidden rounded-xl border border-slate-800 bg-[#0B1120]">
        <table className="w-full text-left text-xs">
          <thead className="border-b border-slate-800 bg-slate-900/60 text-slate-400">
            <tr>
              <th className="px-4 py-3">Decision Title</th>
              <th className="px-4 py-3">Domain</th>
              <th className="px-4 py-3">Outcome</th>
              <th className="px-4 py-3">Confidence</th>
              <th className="px-4 py-3">Conflicts / Missing</th>
              <th className="px-4 py-3">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {isLoading ? (
              <tr>
                <td colSpan={6} className="px-4 py-8 text-center text-slate-500">
                  Loading...
                </td>
              </tr>
            ) : decisions.length === 0 ? (
              <tr>
                <td colSpan={6} className="px-4 py-8 text-center text-slate-500">
                  No matching decisions found.
                </td>
              </tr>
            ) : (
              decisions.map((d) => (
                <tr key={d.id} className="hover:bg-slate-900/40">
                  <td className="px-4 py-3 font-medium text-white">{d.title}</td>
                  <td className="px-4 py-3 text-slate-400">{d.domain}</td>
                  <td className="px-4 py-3">
                    <StatusBadge label={d.decision_category} />
                  </td>
                  <td className="px-4 py-3 text-slate-300">
                    {d.confidence_score !== null && d.confidence_score !== undefined ? `${d.confidence_score}/100` : "—"}
                  </td>
                  <td className="px-4 py-3 text-slate-400">
                    {d.conflict_count} conflicts · {d.missing_count} missing
                  </td>
                  <td className="px-4 py-3">
                    <Link to={`/decisions/${d.id}`} className="text-cyan-400 hover:underline">
                      Inspect Audit →
                    </Link>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
