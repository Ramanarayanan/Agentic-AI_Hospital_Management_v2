from backend.app.agents import Guardian, Scribe
from backend.app.adapters import FhirBundle, DdiResult, DdiKnowledgeAdapter, SyntheticFhirAdapter
from backend.app.config import settings

class NoDdi:
    def check(self, codes): return DdiResult("UNKNOWN", "No configured knowledge source.", complete=False)

def test_missing_interaction_source_is_unknown():
    checks = Guardian(NoDdi()).evaluate(FhirBundle(patient={"resourceType": "Patient", "id": "p1"}), [])
    assert next(x for x in checks if x.check_name == "drug_drug_interactions").status == "UNKNOWN"

def test_unconfigured_real_ddi_adapter_is_unknown(monkeypatch):
    monkeypatch.setattr(settings, "ddi_api_url", None)
    monkeypatch.setattr(settings, "ddi_api_token", None)
    monkeypatch.setattr(settings, "ddi_source_name", None)
    monkeypatch.setattr(settings, "ddi_source_version", None)
    assert DdiKnowledgeAdapter().check([{"system": "rxnorm", "code": "123"}]).status == "UNKNOWN"

def test_synthetic_adapter_only_returns_known_fixture():
    adapter = SyntheticFhirAdapter()
    bundle = adapter.retrieve_patient_context("synthetic-patient-001")
    assert bundle.patient["resourceType"] == "Patient"
    assert bundle.complete is True
    assert all(ref["source"] == "synthetic-fixture-v1" for ref in bundle.references)

def test_synthetic_adapter_rejects_unknown_patient():
    import pytest
    with pytest.raises(KeyError):
        SyntheticFhirAdapter().retrieve_patient_context("real-or-unknown-id")

def test_synthetic_fixture_does_not_pass_clinical_completeness():
    checks = Guardian(NoDdi()).evaluate(SyntheticFhirAdapter().retrieve_patient_context("synthetic-patient-001"), [])
    assert next(x for x in checks if x.check_name == "patient_context_completeness").status == "UNKNOWN"

def test_scribe_is_explicitly_a_review_draft():
    note = Scribe().draft("synthetic-patient-001", FhirBundle(patient={"resourceType": "Patient", "id": "synthetic-patient-001"}), [], "Review medicines")
    assert "NOT A DIAGNOSIS OR TREATMENT RECOMMENDATION" in note
