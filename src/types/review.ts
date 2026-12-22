export type CheckStatus = 'PASS' | 'FLAG' | 'UNKNOWN';
export interface EvidenceReference {
  source: string;
  resource_type?: string | null;
  resource_id?: string | null;
  source_version?: string | null;
  retrieved_at?: string | null;
}
export interface SafetyCheck {
  check_name: string;
  status: CheckStatus;
  explanation: string;
  evidence: EvidenceReference[];
}
export interface ReviewResponse {
  review_id: string;
  status: 'PENDING_CLINICIAN_APPROVAL' | 'APPROVED' | 'REJECTED' | 'REQUIRES_MORE_INFORMATION';
  clinical_review_required: boolean;
  safety_checks: SafetyCheck[];
  evidence_summary: string;
  scribe_note: string;
  created_at: string;
  decision_by?: string | null;
  decision_at?: string | null;
  decision_reason?: string | null;
}
export interface HealthResponse {
  status: string;
  environment: string;
  fhir_mode: string;
  fhir_configured: boolean;
  ddi_configured: boolean;
  auth_mode: string;
  clinician_auth_configured: boolean;
}