"""Shared test setup: every test runs with a test-only audit signing key.

A real AIRP_SIGNING_KEY in the shell is removed for each test, so the suite gives the same
result on a machine that signs runs. Tests that need Ed25519 set their own throwaway key.
"""

import os

import pytest

# Removed before any fixture runs, including module- and session-scoped ones.
os.environ.pop("AIRP_SIGNING_KEY", None)


@pytest.fixture(autouse=True)
def audit_key(monkeypatch):
    monkeypatch.delenv("AIRP_SIGNING_KEY", raising=False)
    monkeypatch.setenv("AIRP_AUDIT_KEY", "test-only-key-0123456789abcdef0123456789")
