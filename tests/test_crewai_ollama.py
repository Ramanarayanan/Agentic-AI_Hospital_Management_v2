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
