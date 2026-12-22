import pytest

from backend.app.adapters import DdiKnowledgeAdapter, SyntheticFhirAdapter
from backend.app.agents import Archivist, Guardian, Scribe
from backend.app.crewai_runner import CrewAIFlowRunner


def test_crewai_flow_runs_existing_deterministic_agents():
    pytest.importorskip("crewai")

    runner = CrewAIFlowRunner(
        Archivist(SyntheticFhirAdapter()),
        Guardian(DdiKnowledgeAdapter()),
        Scribe(),
    )
    state, checks, summary, note, context = runner.run(
        "synthetic-patient-001",
        "Review the reconciled medication list.",
        [],
    )

    assert state == "PENDING_CLINICIAN_APPROVAL"
    assert next(c for c in checks if c.check_name == "patient_context_completeness").status == "UNKNOWN"
    assert next(c for c in checks if c.check_name == "drug_drug_interactions").status == "UNKNOWN"
    assert "NOT A DIAGNOSIS OR TREATMENT RECOMMENDATION" in note
    assert "FHIR retrieval complete=True" in summary
    assert context.patient["id"] == "synthetic-patient-001"
