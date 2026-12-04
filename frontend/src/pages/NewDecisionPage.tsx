import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Plus, Trash2, Upload, Sparkles } from "lucide-react";
import { api } from "../services/api";
import type { DomainType, EvidenceInput } from "../types/api";

const EMPTY_ROW: EvidenceInput = {
  attribute_key: "monthly_income",
  value: "",
  value_type: "numeric",
  evidence_content: "",
  source_name: "Applicant Form",
  source_type: "user_provided",
  verification_status: "UNVERIFIED",
  reliability_score: 50,
};

export function NewDecisionPage() {
  const navigate = useNavigate();
  const [title, setTitle] = useState("");
  const [domain, setDomain] = useState<DomainType>("financial_risk");
  const [evidence, setEvidence] = useState<EvidenceInput[]>([{ ...EMPTY_ROW }]);
  const [uploadPreview, setUploadPreview] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const loadHackathonConflictPreset = () => {
    setTitle("Hackathon Demo — Conflicting Income Assessment");
    setDomain("financial_risk");
    setEvidence([
      {
        attribute_key: "monthly_income",
        value: 80000,
        value_type: "numeric",
        evidence_content: "Self-declared monthly income = ₹80,000",
        source_name: "Self-Declared Application",
        source_type: "user_provided",
        verification_status: "UNVERIFIED",
        reliability_score: 45,
      },
      {
        attribute_key: "monthly_income",
        value: 45000,
        value_type: "numeric",
        evidence_content: "Uploaded payslip shows monthly income = ₹45,000",
        source_name: "Uploaded Payslip PDF",
        source_type: "uploaded_document",
        verification_status: "UNVERIFIED",
        reliability_score: 55,
      },
      {
        attribute_key: "employment_status",
        value: "active",
        value_type: "status",
        evidence_content: "Employment status reported as active",
        source_name: "Application Form",
        source_type: "user_provided",
        verification_status: "UNVERIFIED",
        reliability_score: 50,
      },
    ]);
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setError(null);
    const fd = new FormData();
    fd.append("file", file);
    try {
      const res = await api.uploadFile(fd);
      setUploadPreview(res.parsed);
      if (res.parsed?.candidate_evidence?.length) {
        const extracted: EvidenceInput[] = res.parsed.candidate_evidence.map((c: any) => ({
          attribute_key: c.attribute_key,
          value: c.value,
          value_type: c.value_type,
          evidence_content: c.evidence_content,
          source_name: file.name,
          source_type: "uploaded_document",
          verification_status: "UNVERIFIED",
          reliability_score: 55,
        }));
        setEvidence((prev) => [...prev.filter((r) => r.value !== ""), ...extracted]);
      }
    } catch (err: any) {
      setError(err.message || "File upload failed");
    }
  };

  const updateRow = (idx: number, patch: Partial<EvidenceInput>) => {
    setEvidence((prev) => prev.map((r, i) => (i === idx ? { ...r, ...patch } : r)));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const cleanEvidence = evidence.filter((r) => r.attribute_key.trim() && String(r.value).trim() !== "");
      const created = await api.createDecision({
        title: title.trim() || `${domain} Assessment`,
        domain,
        evidence: cleanEvidence,
      });
      navigate(`/decisions/${created.id}`);
    } catch (err: any) {
      setError(err.message || "Evaluation failed");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">New Decision Evaluation</h1>
          <p className="text-xs text-slate-400">
            Ingest documents or structured evidence, detect conflicts, and generate an auditable decision.
          </p>
        </div>
        <button
          type="button"
          onClick={loadHackathonConflictPreset}
          className="inline-flex items-center gap-2 rounded-lg border border-cyan-500/40 bg-cyan-500/10 px-3.5 py-2 text-xs font-semibold text-cyan-300 hover:bg-cyan-500/20"
        >
          <Sparkles className="h-3.5 w-3.5" />
          Load ₹80k vs ₹45k Conflict Demo
        </button>
      </div>

      {error && (
        <div className="rounded-lg border border-rose-500/40 bg-rose-500/10 p-3 text-xs text-rose-300">{error}</div>
      )}

      <form onSubmit={handleSubmit} className="space-y-6">
        <div className="grid gap-4 rounded-xl border border-slate-800 bg-[#0B1120] p-6 md:grid-cols-2">
          <div>
            <label className="mb-1 block text-xs font-medium text-slate-300">Decision Title</label>
            <input
              required
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g., Q4 Personal Loan Assessment #1042"
              className="w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white focus:border-cyan-500 focus:outline-none"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-medium text-slate-300">Target Domain</label>
            <select
              value={domain}
              onChange={(e) => setDomain(e.target.value as DomainType)}
              className="w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white focus:border-cyan-500 focus:outline-none"
            >
              <option value="financial_risk">Domain A: Financial Risk Assessment</option>
              <option value="insurance_claims">Domain B: Insurance Claims Assessment</option>
              <option value="enterprise_decision">Domain C: Enterprise Decision Intelligence</option>
            </select>
          </div>
        </div>

        {/* File Ingestion */}
        <div className="rounded-xl border border-slate-800 bg-[#0B1120] p-6">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <h2 className="text-sm font-semibold text-white">Document & Data Ingestion (CSV, JSON, PDF, TXT)</h2>
              <p className="text-xs text-slate-400">
                Uploaded files are parsed as untrusted candidate evidence and never auto-marked as verified.
              </p>
            </div>
            <label className="inline-flex cursor-pointer items-center gap-2 rounded-lg border border-slate-700 bg-slate-900 px-4 py-2 text-xs font-medium text-slate-200 hover:bg-slate-800">
              <Upload className="h-3.5 w-3.5 text-cyan-400" />
              Upload File
              <input type="file" accept=".csv,.json,.pdf,.txt" onChange={handleFileUpload} className="hidden" />
            </label>
          </div>
          {uploadPreview && (
            <div className="mt-4 rounded-lg border border-slate-800 bg-slate-950 p-3 text-xs text-slate-300">
              Parsed <strong>{uploadPreview.file_type?.toUpperCase()}</strong> ({uploadPreview.row_count} rows/pages,{" "}
              {uploadPreview.candidate_evidence?.length || 0} candidate facts extracted).
            </div>
          )}
        </div>

        {/* Structured Evidence Builder */}
        <div className="rounded-xl border border-slate-800 bg-[#0B1120] p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-white">Evidence Items ({evidence.length})</h2>
            <button
              type="button"
              onClick={() => setEvidence((prev) => [...prev, { ...EMPTY_ROW }])}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 px-3 py-1.5 text-xs text-slate-200 hover:bg-slate-800"
            >
              <Plus className="h-3.5 w-3.5" /> Add Evidence
            </button>
          </div>

          {evidence.map((ev, idx) => (
            <div key={idx} className="grid gap-3 rounded-lg border border-slate-800/80 bg-slate-900/50 p-4 md:grid-cols-6">
              <input
                placeholder="attribute_key"
                value={ev.attribute_key}
                onChange={(e) => updateRow(idx, { attribute_key: e.target.value })}
                className="rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-xs text-white"
              />
              <input
                placeholder="Value (e.g. 80000)"
                value={ev.value}
                onChange={(e) => updateRow(idx, { value: e.target.value })}
                className="rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-xs text-white"
              />
              <select
                value={ev.value_type}
                onChange={(e) => updateRow(idx, { value_type: e.target.value as any })}
                className="rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-xs text-white"
              >
                <option value="numeric">numeric</option>
                <option value="status">status</option>
                <option value="categorical">categorical</option>
                <option value="date">date</option>
                <option value="string">string</option>
              </select>
              <input
                placeholder="Source name"
                value={ev.source_name}
                onChange={(e) => updateRow(idx, { source_name: e.target.value })}
                className="rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-xs text-white"
              />
              <select
                value={ev.verification_status}
                onChange={(e) => updateRow(idx, { verification_status: e.target.value as any })}
                className="rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-xs text-white"
              >
                <option value="UNVERIFIED">UNVERIFIED</option>
                <option value="VERIFIED">VERIFIED</option>
                <option value="DISPUTED">DISPUTED</option>
              </select>
              <div className="flex items-center gap-2">
                <input
                  placeholder="Description"
                  value={ev.evidence_content}
                  onChange={(e) => updateRow(idx, { evidence_content: e.target.value })}
                  className="w-full rounded border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-xs text-white"
                />
                <button
                  type="button"
                  onClick={() => setEvidence((prev) => prev.filter((_, i) => i !== idx))}
                  className="text-slate-500 hover:text-rose-400"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </div>
          ))}
        </div>

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={submitting}
            className="rounded-lg bg-cyan-500 px-6 py-2.5 text-sm font-semibold text-slate-950 hover:bg-cyan-400 disabled:opacity-50"
          >
            {submitting ? "Evaluating Decision Pipeline..." : "Run Self-Auditing Decision Engine"}
          </button>
        </div>
      </form>
    </div>
  );
}
