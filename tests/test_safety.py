from backend.app.safety import evaluate_safety

def test_missing_knowledge_fails_closed():
    checks = evaluate_safety(False, False)
    assert checks
    assert all(check.status == "UNKNOWN" for check in checks)

def test_no_unknown_is_reported_as_pass():
    checks = evaluate_safety(False, False)
    assert not any(check.status == "PASS" for check in checks)
