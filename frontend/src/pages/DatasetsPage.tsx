import React, { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Upload } from "lucide-react";
import { api } from "../services/api";
import { StatusBadge } from "../components/Badge";

export function DatasetsPage() {
  const queryClient = useQueryClient();
  const [name, setName] = useState("");
  const [provider, setProvider] = useState("CFPB / Public Open Data");
  const [licenseName, setLicenseName] = useState("Public Domain / CC0");
  const [provType, setProvType] = useState("original_real_world");
  const [error, setError] = useState<string | null>(null);

  const { data: datasets = [] } = useQuery({
    queryKey: ["datasets"],
    queryFn: api.listDatasets,
  });

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setError(null);
    const fd = new FormData();
    fd.append("file", file);
    fd.append("register_as_dataset", "true");
    fd.append("dataset_name", name || file.name);
    fd.append("provider", provider);
    fd.append("license_name", licenseName);
    fd.append("data_provenance_type", provType);
    try {
      await api.uploadFile(fd);
      queryClient.invalidateQueries({ queryKey: ["datasets"] });
    } catch (err: any) {
      setError(err.message || "Dataset upload failed");
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Real-World Dataset Registry</h1>
        <p className="text-xs text-slate-400">
          Track dataset provenance, licensing, schema quality, and limitations. Synthetic data is never labeled as real-world.
        </p>
      </div>

      {error && (
        <div className="rounded-lg border border-rose-500/40 bg-rose-500/10 p-3 text-xs text-rose-300">{error}</div>
      )}

      <div className="grid gap-4 rounded-xl border border-slate-800 bg-[#0B1120] p-6 md:grid-cols-4">
        <input
          placeholder="Dataset name"
          value={name}
          onChange={(e) => setName(e.target.value)}
          className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-xs text-white"
        />
        <input
          placeholder="Provider"
          value={provider}
          onChange={(e) => setProvider(e.target.value)}
          className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-xs text-white"
        />
        <select
          value={provType}
          onChange={(e) => setProvType(e.target.value)}
          className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-xs text-white"
        >
          <option value="original_real_world">Original Real-World Data</option>
          <option value="preprocessed_real_world">Preprocessed Real-World Data</option>
          <option value="derived_features">Derived Features</option>
          <option value="synthetic_test_data">Synthetic Test Data</option>
        </select>
        <label className="inline-flex cursor-pointer items-center justify-center gap-2 rounded-lg bg-cyan-500 px-4 py-2 text-xs font-semibold text-slate-950 hover:bg-cyan-400">
          <Upload className="h-3.5 w-3.5" /> Register & Upload CSV/JSON
          <input type="file" accept=".csv,.json" onChange={handleUpload} className="hidden" />
        </label>
      </div>

      <div className="space-y-3">
        {datasets.length === 0 ? (
          <div className="rounded-xl border border-slate-800 bg-[#0B1120] p-8 text-center text-xs text-slate-500">
            No datasets registered yet. Upload a CSV/JSON dataset or run the real-world dataset ingestion script.
          </div>
        ) : (
          datasets.map((ds: any) => (
            <div key={ds.id} className="rounded-xl border border-slate-800 bg-[#0B1120] p-5 text-xs">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="text-sm font-semibold text-white">{ds.name}</div>
                <StatusBadge label={ds.data_provenance_type} />
              </div>
              <div className="mt-1 text-slate-400">
                Provider: {ds.provider} · License: {ds.license_name} · Records: {ds.record_count} · Fields: {ds.field_count}
              </div>
              <p className="mt-2 text-slate-300">{ds.intended_purpose}</p>
              <p className="mt-1 text-amber-300/90">Limitations: {ds.limitations}</p>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
