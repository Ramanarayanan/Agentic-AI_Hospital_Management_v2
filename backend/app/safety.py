from .schemas import SafetyCheck

def evaluate_safety(patient_context_available: bool, drug_knowledge_available: bool) -> list[SafetyCheck]:
    # Fail closed: absence of a verified source is UNKNOWN, never PASS.
    return [
        SafetyCheck(
            check_name="patient_context",
            status="UNKNOWN" if not patient_context_available else "UNKNOWN",
            explanation="A production EHR adapter and validated patient-context review are required.",
        ),
        SafetyCheck(
            check_name="drug_interactions",
            status="UNKNOWN" if not drug_knowledge_available else "UNKNOWN",
            explanation="No verified interaction database is connected; no interaction conclusion can be made.",
        ),
        SafetyCheck(
            check_name="allergy_review",
            status="UNKNOWN",
            explanation="Allergy status must be reconciled against a trusted clinical record by a clinician.",
        ),
    ]
