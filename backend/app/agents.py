from __future__ import annotations
from typing import Any
from .adapters import FhirBundle
from .schemas import SafetyCheck, EvidenceReference

RXNORM = "http://www.nlm.nih.gov/research/umls/rxnorm"

def _codes(resource: dict[str, Any], path: str) -> set[tuple[str, str]]:
    current: Any = resource
    for part in path.split("."):
        if isinstance(current, list):
            current = [item.get(part) for item in current if isinstance(item, dict)]
        elif isinstance(current, dict):
            current = current.get(part)
        else:
            current = None
    stack = current if isinstance(current, list) else [current]
    return {(str(x["system"]).lower(), str(x["code"])) for x in stack if isinstance(x, dict) and x.get("system") and x.get("code")}

class Archivist:
    """Retrieves source-linked patient context; does not interpret clinical meaning."""
    def __init__(self, fhir_adapter): self.fhir = fhir_adapter
    def retrieve(self, patient_id: str) -> FhirBundle: return self.fhir.retrieve_patient_context(patient_id)

class Guardian:
    """Deterministic safety gate. No model-based inference and no UNKNOWN-to-PASS conversion."""
    def __init__(self, ddi_adapter): self.ddi = ddi_adapter

    def evaluate(self, context: FhirBundle, proposed_medications: list[str]) -> list[SafetyCheck]:
        checks = []
        allergy_refs = [EvidenceReference(source=r["source"], resource_type=r["resource_type"], resource_id=r["resource_id"]) for r in context.references if r["resource_type"] == "AllergyIntolerance"]
        synthetic_source = any(str(ref.get("source", "")).startswith("synthetic-") for ref in context.references)
        context_verified = context.complete and not synthetic_source
        context_explanation = ("FHIR reads completed." if context_verified else "Synthetic fixture data is not a verified patient record." if synthetic_source else "One or more FHIR resource searches failed or were paginated.")
        checks.append(SafetyCheck(check_name="patient_context_completeness", status="PASS" if context_verified else "UNKNOWN", explanation=context_explanation, evidence=[]))
        allergy_codes = set()
        for allergy in context.allergies:
            status_codings = allergy.get("clinicalStatus", {}).get("coding", [])
            if any(item.get("code") == "inactive" for item in status_codings if isinstance(item, dict)): continue
            allergy_codes |= _codes(allergy, "code.coding")
        proposed_codes = { (RXNORM, med.removeprefix("urn:rxnorm:")) for med in proposed_medications if med.startswith("urn:rxnorm:") }
        if allergy_codes.intersection(proposed_codes):
            checks.append(SafetyCheck(check_name="coded_allergy_match", status="FLAG", explanation="An exact coded match exists between a proposed RxNorm concept and a recorded allergy concept; clinician assessment is required.", evidence=allergy_refs))
        else:
            checks.append(SafetyCheck(check_name="coded_allergy_match", status="UNKNOWN", explanation="No confirmed coded allergy match was established. This does not prove absence of allergy; concept mapping and clinical reconciliation are required.", evidence=allergy_refs))
        medication_codes = [{"system": RXNORM, "code": code} for _, code in proposed_codes]
        for resource in context.medication_requests + context.medication_statements:
            medication_codes.extend({"system": RXNORM, "code": code} for system, code in _codes(resource, "medicationCodeableConcept.coding") if system == RXNORM)
        ddi = self.ddi.check(medication_codes)
        checks.append(SafetyCheck(check_name="drug_drug_interactions", status=ddi.status if ddi.complete else "UNKNOWN", explanation=ddi.explanation, evidence=[EvidenceReference(source=ddi.source_name or "DDI adapter", source_version=ddi.source_version)]))
        return checks

class Scribe:
    """Creates an evidence-oriented draft; no clinical recommendations."""
    def draft(self, patient_id: str, context: FhirBundle, checks: list[SafetyCheck], question: str) -> str:
        meds = len(context.medication_requests) + len(context.medication_statements)
        lines = ["CLINICIAN REVIEW DRAFT — NOT A DIAGNOSIS OR TREATMENT RECOMMENDATION", f"Patient reference: {patient_id}", f"Review question: {question}", f"Retrieved records: {meds} medication records, {len(context.allergies)} allergy records, {len(context.conditions)} condition records, {len(context.observations)} observations.", "Safety checks:"]
        lines.extend(f"- {c.check_name}: {c.status}. {c.explanation}" for c in checks)
        lines.append("Limitations: verify source records, medication reconciliation, allergies, dose, route, renal/hepatic function, pregnancy status where relevant, and local protocols. UNKNOWN must not be treated as safe.")
        return "\n".join(lines)

class Orchestrator:
    """Coordinates Archivist -> Guardian -> Scribe -> clinician approval queue."""
    def __init__(self, archivist, guardian, scribe): self.archivist, self.guardian, self.scribe = archivist, guardian, scribe
    def run(self, patient_id, question, proposed_medications):
        context = self.archivist.retrieve(patient_id)
        checks = self.guardian.evaluate(context, proposed_medications)
        note = self.scribe.draft(patient_id, context, checks, question)
        state = "PENDING_CLINICIAN_APPROVAL" if context.patient else "REQUIRES_MORE_INFORMATION"
        summary = f"FHIR retrieval complete={context.complete}; source resources={len(context.references)}."
        return state, checks, summary, note, context
