export type DomainType = "financial_risk" | "insurance_claims" | "enterprise_decision";
export type DecisionCategory = "APPROVE" | "REJECT" | "REVIEW" | "INSUFFICIENT_EVIDENCE";

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: string;
  organization_id?: string;
  organization_name?: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface EvidenceInput {
  attribute_key: string;
  value: string | number;
  value_type: "numeric" | "categorical" | "date" | "status" | "string";
  evidence_content: string;
  evidence_category?: string;
  source_name: string;
  source_type:
    | "user_provided"
    | "uploaded_document"
    | "public_dataset"
    | "external_api"
    | "system_generated"
    | "independently_verified";
  source_reference?: string;
  reliability_score?: number;
  verification_status: "UNVERIFIED" | "PENDING" | "VERIFIED" | "DISPUTED";
}

export interface EvidenceItem {
  id: string;
  decision_id: string;
  source_id: string;
  source_name?: string;
  source_type?: string;
  source_reference?: string;
  attribute_key: string;
  evidence_content: string;
  extracted_fact: Record<string, unknown>;
  normalized_value: string;
  value_type: string;
  evidence_category: string;
  reliability_score: number;
  collection_timestamp: string;
  verification_status: string;
  supporting_or_conflicting: string;
  provenance_metadata: Record<string, unknown>;
}

export interface ConflictItem {
  id: string;
  attribute_key: string;
  conflict_type: string;
  severity: string;
  severity_score: number;
  explanation: string;
  decision_impact: string;
  resolution_status: string;
}

export interface MissingInfoItem {
  id: string;
  field_name: string;
  importance: string;
  reason: string;
  expected_evidence: string;
  decision_impact: string;
  resolution_status: string;
}

export interface ConfidenceAssessment {
  overall_score: number;
  confidence_category: string;
  score_type: string;
  evidence_quality: number;
  source_reliability: number;
  completeness: number;
  consistency: number;
  policy_coverage: number;
  model_reliability: number;
  weights_used: Record<string, number>;
  positive_contributors: string[];
  negative_contributors: string[];
  uncertainty_factors: string[];
  limitations: string;
}

export interface DecisionSummary {
  id: string;
  title: string;
  domain: DomainType;
  decision_category: DecisionCategory;
  status: string;
  engine_version: string;
  policy_version_id?: string;
  explanation: string;
  created_at: string;
  confidence_score?: number;
  confidence_category?: string;
  conflict_count: number;
  missing_count: number;
}

export interface DecisionDetail {
  id: string;
  organization_id: string;
  title: string;
  domain: DomainType;
  decision_category: DecisionCategory;
  engine_version: string;
  policy_version_id?: string;
  input_summary: Record<string, unknown>;
  rules_triggered: Array<Record<string, unknown>>;
  reasoning_trace: Array<Record<string, unknown>>;
  predicted_outcome: Record<string, unknown>;
  explanation: string;
  status: string;
  created_at: string;
  confidence?: ConfidenceAssessment;
  evidence: EvidenceItem[];
  conflicts: ConflictItem[];
  missing_information: MissingInfoItem[];
}
