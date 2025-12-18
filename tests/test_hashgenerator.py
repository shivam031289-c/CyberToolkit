"""
tests/test_hashgenerator.py
------------------------------
Unit tests for security.hashgenerator.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from security import hashgenerator


def test_hashgenerator_success():
    result = hashgenerator.run("hello world")
    assert result["status"] == "success"
    digests = result["data"]["digests"]
    assert digests["md5"] == "5eb63bbbe01eeed093cb22bb8f5acdc3"
    assert digests["sha256"] == (
        "b94d27b9934d3e08a52e52d7da7dabfac484efe37a5380ee9088f7ace2efcde9"
    )


def test_hashgenerator_rejects_empty_input():
    result = hashgenerator.run("")
    assert result["status"] == "error"


def test_hashgenerator_rejects_bad_algorithm():
    result = hashgenerator.run("hi", algorithms=["md5", "notreal"])
    assert result["status"] == "error"
    assert "notreal" in result["error"]
