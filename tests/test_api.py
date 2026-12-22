from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_review_requires_clinician_approval():
    response = client.post("/v1/reviews", json={
        "patient_reference": "demo-patient-1",
        "clinical_question": "Please review the medication list for this patient.",
        "medication_names": ["ExampleMed"],
        "known_allergies": []
    })
    assert response.status_code == 200
    body = response.json()
    assert body["clinical_review_required"] is True
    assert body["status"] == "PENDING_CLINICIAN_APPROVAL"
    assert all(item["status"] == "UNKNOWN" for item in body["safety_checks"])
