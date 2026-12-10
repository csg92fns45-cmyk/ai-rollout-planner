"""Shared test setup: every test runs with a test-only audit signing key."""

import pytest


@pytest.fixture(autouse=True)
def audit_key(monkeypatch):
    monkeypatch.setenv("AIRP_AUDIT_KEY", "test-only-key-0123456789abcdef0123456789")
