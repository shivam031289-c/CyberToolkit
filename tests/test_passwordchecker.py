"""
tests/test_passwordchecker.py
--------------------------------
Unit tests for security.passwordchecker.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from security import passwordchecker


def test_passwordchecker_rejects_empty():
    result = passwordchecker.run("")
    assert result["status"] == "error"


def test_passwordchecker_flags_common_password():
    result = passwordchecker.run("123456")
    assert result["status"] == "success"
    assert result["data"]["is_commonly_used"] is True
    assert result["data"]["strength_rating"] == "very weak"


def test_passwordchecker_rates_strong_password_highly():
    result = passwordchecker.run("Tr0ub4dor&3xample!")
    assert result["status"] == "success"
    assert result["data"]["strength_rating"] in ("strong", "very strong")
    assert result["data"]["is_commonly_used"] is False


def test_passwordchecker_gives_suggestions_for_weak_password():
    result = passwordchecker.run("abcdefgh")
    assert result["status"] == "success"
    assert len(result["data"]["suggestions"]) > 0
