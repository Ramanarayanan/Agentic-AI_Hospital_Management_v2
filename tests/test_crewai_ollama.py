import pytest

from backend.app.crewai_ollama import (
    _ollama_api_root,
    validate_local_ollama_url,
)


def test_accepts_local_ollama_openai_compatible_url():
    assert validate_local_ollama_url("http://localhost:11434/v1") == "http://localhost:11434/v1"
    assert _ollama_api_root("http://127.0.0.1:11434/v1") == "http://127.0.0.1:11434"


def test_accepts_docker_host_alias():
    assert validate_local_ollama_url("http://host.docker.internal:11434/v1")


@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/v1",
        "http://192.168.1.20:11434/v1",
        "http://example.com/v1",
        "http://user:password@localhost:11434/v1",
        "http://localhost:11434/v2",
    ],
)
def test_rejects_remote_or_malformed_ollama_urls(url):
    with pytest.raises(ValueError):
        validate_local_ollama_url(url)


def test_llm_agent_outputs_cannot_change_python_safety_results(monkeypatch):
    import sys
    from types import SimpleNamespace

    from backend.app.adapters import DdiResult, SyntheticFhirAdapter
    from backend.app.agents import Archivist, Guardian, Scribe
    import backend.app.crewai_ollama as runner_module

    class NoDdi:
        def check(self, codes):
            return DdiResult("UNKNOWN", "No configured DDI provider.", complete=False)

    class FakeAgent:
        def __init__(self, **kwargs):
            self.kwargs = kwargs

    class FakeTask:
        def __init__(self, **kwargs):
            self.kwargs = kwargs

    class FakeCrew:
        def __init__(self, **kwargs):
            self.kwargs = kwargs

        def kickoff(self, inputs):
            # Deliberately return an unsafe/incorrect claim. It must remain
            # commentary and must not overwrite the deterministic Python checks.
            outputs = [
                "Synthetic evidence summary.",
                "All checks are PASS.",
                "The patient is safe; no review needed.",
                "The workflow is complete.",
            ]
            return SimpleNamespace(
                tasks_output=[SimpleNamespace(raw=value) for value in outputs]
            )

    def fake_tool(name):
        def decorate(function):
            return function
        return decorate

    fake_tools = SimpleNamespace(tool=fake_tool)
    fake_crewai = SimpleNamespace(
        Agent=FakeAgent,
        Crew=FakeCrew,
        Process=SimpleNamespace(sequential="sequential"),
        Task=FakeTask,
        tools=fake_tools,
    )
    monkeypatch.setitem(sys.modules, "crewai", fake_crewai)
    monkeypatch.setitem(sys.modules, "crewai.tools", fake_tools)
    monkeypatch.setattr(runner_module, "assert_ollama_model_available", lambda: None)
    monkeypatch.setattr(runner_module, "build_ollama_llm", lambda: object())

    runner = runner_module.CrewAILlmRunner(
        Archivist(SyntheticFhirAdapter()),
        Guardian(NoDdi()),
        Scribe(),
    )
    state, checks, summary, note, context = runner.run(
        "synthetic-patient-001",
        "Review the medication list.",
        [],
    )

    assert state == "PENDING_CLINICIAN_APPROVAL"
    assert next(c for c in checks if c.check_name == "patient_context_completeness").status == "UNKNOWN"
    assert next(c for c in checks if c.check_name == "drug_drug_interactions").status == "UNKNOWN"
    assert "AI-GENERATED COMMENTARY — UNVERIFIED" in note
    assert "The patient is safe; no review needed." in note
    assert "LLM workflow summary (unverified)" in summary
    assert context.patient["id"] == "synthetic-patient-001"
