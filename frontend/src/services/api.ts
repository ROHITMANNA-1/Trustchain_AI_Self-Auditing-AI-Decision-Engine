import type {
  DecisionDetail,
  DecisionSummary,
  DomainType,
  EvidenceInput,
  TokenResponse,
  User,
} from "../types/api";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

export function getToken(): string | null {
  return localStorage.getItem("trustchain_token");
}

export function setToken(token: string | null) {
  if (token) {
    localStorage.setItem("trustchain_token", token);
  } else {
    localStorage.removeItem("trustchain_token");
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string>),
  };
  if (!(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    if (res.status === 401) {
      setToken(null);
    }
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Request failed");
  }
  return res.json();
}

export const api = {
  health: () => request<{ status: string; database: string; version: string }>("/health"),

  register: (body: {
    email: string;
    full_name: string;
    password: string;
    organization_name: string;
    role?: string;
  }) => request<TokenResponse>("/api/v1/auth/register", { method: "POST", body: JSON.stringify(body) }),

  login: (body: { email: string; password: string }) =>
    request<TokenResponse>("/api/v1/auth/login", { method: "POST", body: JSON.stringify(body) }),

  me: () => request<User>("/api/v1/users/me"),

  listDecisions: (params?: { domain?: string; category?: string; search?: string }) => {
    const qs = new URLSearchParams();
    if (params?.domain) qs.set("domain", params.domain);
    if (params?.category) qs.set("category", params.category);
    if (params?.search) qs.set("search", params.search);
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return request<DecisionSummary[]>(`/api/v1/decisions${suffix}`);
  },

  createDecision: (body: {
    title: string;
    domain: DomainType;
    input_summary?: Record<string, unknown>;
    evidence: EvidenceInput[];
  }) => request<DecisionDetail>("/api/v1/decisions", { method: "POST", body: JSON.stringify(body) }),

  getDecision: (id: string) => request<DecisionDetail>(`/api/v1/decisions/${id}`),

  getGraph: (id: string) =>
    request<{ nodes: any[]; edges: any[]; stats: { node_count: number; edge_count: number } }>(
      `/api/v1/decisions/${id}/graph`
    ),

  getAudit: (id: string) =>
    request<{ audit_record: Record<string, unknown>; integrity_verification: Record<string, unknown> }>(
      `/api/v1/decisions/${id}/audit`
    ),

  exportAuditUrl: (id: string, format: "json" | "pdf") =>
    `${API_BASE}/api/v1/decisions/${id}/audit/export?format=${format}`,

  verifyAudit: (decision_id?: string) =>
    request<Record<string, unknown>>("/api/v1/audit/verify", {
      method: "POST",
      body: JSON.stringify({ decision_id: decision_id || null }),
    }),

  submitFeedback: (id: string, body: { observed_outcome: string; notes: string }) =>
    request<Record<string, unknown>>(`/api/v1/decisions/${id}/feedback`, {
      method: "POST",
      body: JSON.stringify(body),
    }),

  submitReview: (id: string, body: { review_action: string; rationale: string }) =>
    request<Record<string, unknown>>(`/api/v1/decisions/${id}/review`, {
      method: "POST",
      body: JSON.stringify(body),
    }),

  runCounterfactual: (body: {
    decision_id: string;
    resolve_conflicts: boolean;
    verify_all_sources: boolean;
    modified_evidence?: EvidenceInput[];
  }) => request<Record<string, unknown>>("/api/v1/counterfactuals", { method: "POST", body: JSON.stringify(body) }),

  simulatePolicy: (body: {
    domain: DomainType;
    evidence: EvidenceInput[];
    custom_rules: Array<Record<string, unknown>>;
    mandatory_fields: string[];
  }) => request<Record<string, unknown>>("/api/v1/policies/simulate", { method: "POST", body: JSON.stringify(body) }),

  analyticsOverview: () => request<Record<string, any>>("/api/v1/analytics/overview"),
  analyticsCalibration: () => request<Record<string, any>>("/api/v1/analytics/calibration"),
  analyticsErrorAttribution: () => request<Record<string, any>>("/api/v1/analytics/error-attribution"),
  listDatasets: () => request<any[]>("/api/v1/datasets"),

  uploadFile: (formData: FormData) =>
    request<Record<string, any>>("/api/v1/datasets/upload", { method: "POST", body: formData }),
};
