from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
import httpx
from .config import settings

@dataclass
class FhirBundle:
    patient: dict[str, Any] | None
    allergies: list[dict[str, Any]] = field(default_factory=list)
    medication_requests: list[dict[str, Any]] = field(default_factory=list)
    medication_statements: list[dict[str, Any]] = field(default_factory=list)
    conditions: list[dict[str, Any]] = field(default_factory=list)
    observations: list[dict[str, Any]] = field(default_factory=list)
    references: list[dict[str, str | None]] = field(default_factory=list)
    complete: bool = True
    errors: list[str] = field(default_factory=list)

class AdapterUnavailable(RuntimeError):
    pass

class SyntheticFhirAdapter:
    """Deterministic synthetic fixture adapter. Never use with real patient data."""
    SOURCE = "synthetic-fixture-v1"

    def retrieve_patient_context(self, patient_id: str) -> FhirBundle:
        if patient_id != "synthetic-patient-001":
            raise KeyError("Unknown synthetic patient id. Use synthetic-patient-001 in local demo mode.")
        patient = {"resourceType": "Patient", "id": patient_id, "active": True, "name": [{"text": "SYNTHETIC TEST PATIENT"}], "gender": "unknown"}
        allergy = {"resourceType": "AllergyIntolerance", "id": "synthetic-allergy-001", "patient": {"reference": f"Patient/{patient_id}"}, "clinicalStatus": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/allergyintolerance-clinical", "code": "active"}]}, "code": {"text": "Unverified allergy history; coded substance not supplied"}}
        references = [
            {"source": self.SOURCE, "resource_type": "Patient", "resource_id": patient_id},
            {"source": self.SOURCE, "resource_type": "AllergyIntolerance", "resource_id": allergy["id"]},
        ]
        return FhirBundle(patient=patient, allergies=[allergy], references=references, complete=True)

class FhirR4Adapter:
    """Read-only HL7 FHIR R4 adapter. Configure a hospital-approved endpoint and scoped credential."""
    def __init__(self, base_url=None, bearer_token=None, timeout=None):
        self.base_url = (base_url or settings.fhir_base_url or "").rstrip("/")
        self.bearer_token = bearer_token or settings.fhir_bearer_token
        self.timeout = timeout or settings.fhir_timeout_seconds

    def _get(self, path, params=None):
        if not self.base_url or not self.bearer_token:
            raise AdapterUnavailable("FHIR endpoint or scoped bearer credential is not configured.")
        headers = {"Accept": "application/fhir+json", "Authorization": f"Bearer {self.bearer_token}"}
        with httpx.Client(timeout=self.timeout, follow_redirects=False) as client:
            response = client.get(f"{self.base_url}/{path}", params=params, headers=headers)
            response.raise_for_status()
            payload = response.json()
        if not isinstance(payload, dict):
            raise ValueError("FHIR server returned a non-object response.")
        return payload

    @staticmethod
    def _bundle_entries(payload, expected_type):
        if payload.get("resourceType") != "Bundle":
            raise ValueError(f"FHIR search for {expected_type} did not return a Bundle.")
        entries = payload.get("entry", [])
        if not isinstance(entries, list):
            raise ValueError("FHIR Bundle.entry must be an array.")
        return [entry["resource"] for entry in entries if isinstance(entry, dict) and isinstance(entry.get("resource"), dict) and entry["resource"].get("resourceType") == expected_type]

    def retrieve_patient_context(self, patient_id):
        patient = self._get(f"Patient/{patient_id}")
        if patient.get("resourceType") != "Patient" or patient.get("id") != patient_id:
            raise ValueError("FHIR Patient identity did not match requested patient id.")
        result = FhirBundle(patient=patient)
        searches = [
            ("AllergyIntolerance", "allergies", {"patient": f"Patient/{patient_id}", "_count": "100"}),
            ("MedicationRequest", "medication_requests", {"patient": f"Patient/{patient_id}", "status": "active", "_count": "100"}),
            ("MedicationStatement", "medication_statements", {"patient": f"Patient/{patient_id}", "status": "active", "_count": "100"}),
            ("Condition", "conditions", {"patient": f"Patient/{patient_id}", "_count": "100"}),
            ("Observation", "observations", {"patient": f"Patient/{patient_id}", "_sort": "-date", "_count": "50"}),
        ]
        for resource_type, attr, params in searches:
            try:
                bundle = self._get(resource_type, params)
                items = self._bundle_entries(bundle, resource_type)
                setattr(result, attr, items)
                result.references.extend({"source": self.base_url, "resource_type": resource_type, "resource_id": item.get("id")} for item in items)
                if any(isinstance(link, dict) and link.get("relation") == "next" for link in bundle.get("link", [])):
                    result.complete = False
                    result.errors.append(f"{resource_type} results are paginated; only the first page was retrieved.")
            except Exception as exc:
                result.complete = False
                result.errors.append(f"{resource_type} retrieval failed: {type(exc).__name__}.")
        result.references.insert(0, {"source": self.base_url, "resource_type": "Patient", "resource_id": patient_id})
        return result

@dataclass
class DdiResult:
    status: str
    explanation: str
    source_name: str | None = None
    source_version: str | None = None
    findings: list[dict[str, Any]] = field(default_factory=list)
    complete: bool = False

class DdiKnowledgeAdapter:
    """Strict integration boundary for a licensed clinical DDI service; not an interaction engine."""
    def __init__(self):
        self.url, self.token = settings.ddi_api_url, settings.ddi_api_token
        self.source_name, self.source_version = settings.ddi_source_name, settings.ddi_source_version

    def check(self, medication_codes):
        if not all([self.url, self.token, self.source_name, self.source_version]):
            return DdiResult("UNKNOWN", "No licensed drug-interaction provider is selected or configured.")
        if not medication_codes:
            return DdiResult("UNKNOWN", "Medication concepts are not coded; interaction check was not run.")
        try:
            with httpx.Client(timeout=10.0, follow_redirects=False) as client:
                response = client.post(self.url, headers={"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"}, json={"medications": medication_codes, "requested_at": datetime.now(timezone.utc).isoformat()})
                response.raise_for_status()
                payload = response.json()
            if not isinstance(payload, dict) or payload.get("status") not in {"PASS", "FLAG"} or not isinstance(payload.get("findings"), list):
                raise ValueError("DDI response schema/status is invalid.")
            complete = payload.get("complete") is True
            status = payload["status"] if complete else "UNKNOWN"
            return DdiResult(status, str(payload.get("summary") or "DDI provider returned a result."), self.source_name, self.source_version, payload["findings"], complete)
        except Exception as exc:
            return DdiResult("UNKNOWN", f"DDI provider unavailable or response invalid ({type(exc).__name__}); no negative conclusion is inferred.")
