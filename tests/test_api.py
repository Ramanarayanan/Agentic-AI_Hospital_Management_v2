from backend.app.schemas import ReviewRequest, ClinicianDecision
from pydantic import ValidationError
import pytest

def test_patient_id_validation_rejects_path_injection():
    with pytest.raises(ValidationError):
        ReviewRequest(patient_id="../Patient/123", clinical_question="Review this medication list.")

def test_proposed_medications_accepts_explicit_rxnorm_urn():
    req = ReviewRequest(patient_id="synthetic-1", clinical_question="Review this medication list.", proposed_medications=["urn:rxnorm:1049502"])
    assert req.proposed_medications == ["urn:rxnorm:1049502"]

def test_proposed_medications_reject_free_text():
    with pytest.raises(ValidationError):
        ReviewRequest(patient_id="synthetic-1", clinical_question="Review this medication list.", proposed_medications=["aspirin"])

def test_clinician_decision_requires_reason():
    with pytest.raises(ValidationError):
        ClinicianDecision(decision="APPROVED", reason="ok")
