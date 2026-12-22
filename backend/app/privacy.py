import re
from dataclasses import dataclass

@dataclass
class MinimisedInput:
    patient_token: str
    clinical_question: str
    medication_names: list[str]
    known_allergies: list[str]

# Illustrative minimisation only. Regexes are not a validated de-identification system.
_PATTERNS = [
    re.compile(r"\\b[\\w.+-]+@[\\w.-]+\\.[A-Za-z]{2,}\\b"),
    re.compile(r"\\b(?:\\+?\\d[\\d ()-]{7,}\\d)\\b"),
]

def minimise(request) -> MinimisedInput:
    question = request.clinical_question
    for pattern in _PATTERNS:
        question = pattern.sub("[REDACTED]", question)
    return MinimisedInput(
        patient_token=f"PATIENT_REF_{abs(hash(request.patient_reference)) % 10**8:08d}",
        clinical_question=question,
        medication_names=request.medication_names,
        known_allergies=request.known_allergies,
    )
