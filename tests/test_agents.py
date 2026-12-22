from backend.app.agents import Guardian, Scribe
from backend.app.adapters import FhirBundle, DdiResult

class NoDdi:
    def check(self, codes): return DdiResult("UNKNOWN", "No configured knowledge source.", complete=False)

def test_missing_interaction_source_is_unknown():
    checks = Guardian(NoDdi()).evaluate(FhirBundle(patient={"resourceType": "Patient", "id": "p1"}), [])
    assert next(x for x in checks if x.check_name == "drug_drug_interactions").status == "UNKNOWN"

def test_scribe_is_explicitly_a_review_draft():
    note = Scribe().draft("p1", FhirBundle(patient={"resourceType": "Patient", "id": "p1"}), [], "Review medicines")
    assert "NOT A DIAGNOSIS OR TREATMENT RECOMMENDATION" in note
