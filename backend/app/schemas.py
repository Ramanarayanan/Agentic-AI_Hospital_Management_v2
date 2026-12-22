from typing import Literal
import re
from pydantic import BaseModel, Field, ConfigDict, field_validator
from uuid import UUID

class ReviewRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    patient_id: str = Field(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9._-]+$")
    clinical_question: str = Field(min_length=5, max_length=4000)
    proposed_medications: list[str] = Field(default_factory=list, max_length=30)

    @field_validator("proposed_medications")
    @classmethod
    def require_explicit_rxnorm_codes(cls, values: list[str]) -> list[str]:
        for value in values:
            if not re.fullmatch(r"urn:rxnorm:[0-9]+", value):
                raise ValueError("Each proposed medication must be a confirmed RxNorm identifier: urn:rxnorm:{RxCUI}.")
        return values

class EvidenceReference(BaseModel):
    source: str
    resource_type: str | None = None
    resource_id: str | None = None
    source_version: str | None = None
    retrieved_at: str | None = None

class SafetyCheck(BaseModel):
    check_name: str
    status: Literal["PASS", "FLAG", "UNKNOWN"]
    explanation: str
    evidence: list[EvidenceReference] = Field(default_factory=list)

class ReviewResponse(BaseModel):
    review_id: UUID
    status: Literal["PENDING_CLINICIAN_APPROVAL", "APPROVED", "REJECTED", "REQUIRES_MORE_INFORMATION"]
    clinical_review_required: bool = True
    safety_checks: list[SafetyCheck]
    evidence_summary: str
    scribe_note: str
    created_at: str
    decision_by: str | None = None
    decision_at: str | None = None
    decision_reason: str | None = None

class ClinicianDecision(BaseModel):
    decision: Literal["APPROVED", "REJECTED"]
    reason: str = Field(min_length=10, max_length=2000)
