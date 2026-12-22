"""Optional CrewAI Flow runner for the existing deterministic clinical agents.

CrewAI controls step scheduling only. No LLM is used for retrieval, safety
classification, clinical reasoning, or review approval.
"""
from __future__ import annotations

from typing import Any


class CrewAIFlowRunner:
    """Execute Archivist -> Guardian -> Scribe through CrewAI Flow."""

    def __init__(self, archivist: Any, guardian: Any, scribe: Any):
        self.archivist = archivist
        self.guardian = guardian
        self.scribe = scribe

    def run(self, patient_id: str, question: str, proposed_medications: list[str]):
        try:
            from crewai.flow.flow import Flow, listen, start
        except ImportError as exc:
            raise RuntimeError(
                "AGENT_EXECUTION_MODE=crewai_flow requires CrewAI. "
                "Install dependencies with: pip install -r requirements.txt"
            ) from exc

        archivist = self.archivist
        guardian = self.guardian
        scribe = self.scribe

        class ClinicalReviewFlow(Flow):
            def __init__(self):
                super().__init__()
                self.context = None
                self.checks = None
                self.result = None

            @start()
            def retrieve_patient_context(self):
                self.context = archivist.retrieve(patient_id)
                return self.context

            @listen(retrieve_patient_context)
            def evaluate_safety(self):
                self.checks = guardian.evaluate(self.context, proposed_medications)
                return self.checks

            @listen(evaluate_safety)
            def prepare_clinician_draft(self):
                note = scribe.draft(patient_id, self.context, self.checks, question)
                state = (
                    "PENDING_CLINICIAN_APPROVAL"
                    if self.context.patient
                    else "REQUIRES_MORE_INFORMATION"
                )
                summary = (
                    f"FHIR retrieval complete={self.context.complete}; "
                    f"source resources={len(self.context.references)}."
                )
                self.result = (state, self.checks, summary, note, self.context)
                return self.result

        flow = ClinicalReviewFlow()
        flow.kickoff()
        if flow.result is None:
            raise RuntimeError("CrewAI Flow completed without producing a clinical review result.")
        return flow.result
