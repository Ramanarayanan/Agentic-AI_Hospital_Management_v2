from dataclasses import dataclass

@dataclass
class KnowledgeResult:
    available: bool
    source_name: str | None
    content: str
    reason: str

class PatientContextAdapter:
    """Replace with an authenticated, audited EHR adapter; never use demo data for care."""
    def retrieve(self, patient_token: str) -> KnowledgeResult:
        return KnowledgeResult(False, None, "", "Patient history integration is not configured.")

class DrugKnowledgeAdapter:
    """Replace with a licensed, versioned, authoritative drug knowledge source."""
    def retrieve(self, medication_names: list[str]) -> KnowledgeResult:
        return KnowledgeResult(False, None, "", "Verified drug knowledge source is not configured.")
