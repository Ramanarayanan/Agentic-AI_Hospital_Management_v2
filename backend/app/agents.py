def summarise_with_agent(clinical_question: str, evidence: str) -> str:
    """Optional non-authoritative summary. Never use this output to determine clinical safety."""
    try:
        from crewai import Agent, Task, Crew, LLM
    except ImportError as exc:
        raise RuntimeError("CrewAI is not installed.") from exc

    import os
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is required when ENABLE_LLM_AGENT=true.")

    llm = LLM(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), api_key=api_key)
    summariser = Agent(
        role="Clinical evidence summariser",
        goal="Summarise only the supplied evidence and explicitly state what is unknown.",
        backstory="You are a cautious documentation assistant. You do not diagnose, prescribe, or infer missing facts.",
        llm=llm,
        allow_delegation=False,
        verbose=False,
    )
    task = Task(
        description=(
            "Summarise the following question and supplied evidence for a licensed clinician. "
            "Do not recommend treatment. Do not infer that a missing check is negative. "
            "List limitations and unknowns.\nQUESTION: {question}\nEVIDENCE: {evidence}"
        ).format(question=clinical_question, evidence=evidence),
        expected_output="A concise evidence-only summary with explicit limitations.",
        agent=summariser,
    )
    return Crew(agents=[summariser], tasks=[task], verbose=False).kickoff().raw
