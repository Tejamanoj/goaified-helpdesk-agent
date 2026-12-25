"""Smoke tests.

Three of these assert that a piece is still a TODO. That is deliberate: they
document what is missing and they will start failing the moment you implement a
piece, which is the point at which you replace them with a real test. Keep the
first two, they should always pass.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from helpdesk import config, guardrails, retrieval

POLICY_DIR = Path(__file__).resolve().parents[1] / "data" / "policies"


def test_missing_settings_fail_with_one_clear_message(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    with pytest.raises(config.ConfigError) as excinfo:
        config.load_settings(env_file=None)

    message = str(excinfo.value)
    assert "DATABASE_URL" in message
    assert "OPENAI_API_KEY" in message
    assert ".env.example" in message


def test_settings_load_when_the_environment_is_complete(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://localhost/helpdesk")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.delenv("TOP_K", raising=False)

    settings = config.load_settings(env_file=None)

    assert settings.top_k == 4
    assert settings.llm_model


def test_policy_documents_are_present():
    paths = retrieval.load_policies(POLICY_DIR)

    assert len(paths) >= 3
    assert all(path.suffix == ".md" for path in paths)


@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="TODO(chunking)")
def test_chunking():
    retrieval.chunk_policies(retrieval.load_policies(POLICY_DIR))


@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="TODO(injection)")
def test_injection_scan():
    guardrails.scan_injection("How many casual leaves do I get?")


@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="TODO(pii)")
def test_pii_redaction():
    guardrails.redact_pii("Call me on 90000 12345.")
