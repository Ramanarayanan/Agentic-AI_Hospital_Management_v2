from typing import Literal
from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID

class ReviewRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    patient_reference: str = Field(min_length=1, max_length=100)
    clinical_question: str = Field(min_length=5, max_length=4000)
    medication_names: list[str] = Field(default_factory=list, max_length=30)
    known_allergies: list[str] = Field(default_factory=list, max_length=30)

class SafetyCheck(BaseModel):
    check_name: str
    status: Literal["PASS", "FLAG", "UNKNOWN"]
    explanation: str

class ReviewResponse(BaseModel):
    review_id: UUID
    status: Literal["PENDING_CLINICIAN_APPROVAL", "REQUIRES_MORE_INFORMATION"]
    clinical_review_required: bool = True
    safety_checks: list[SafetyCheck]
    evidence_summary: str
    agent_summary: str | None = None
