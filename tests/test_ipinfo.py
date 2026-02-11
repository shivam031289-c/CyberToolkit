"""
tests/test_ipinfo.py
-----------------------
Unit tests for analysis.ipinfo.
"""

import os
import sys
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analysis import ipinfo


def test_ipinfo_rejects_invalid_ip():
    result = ipinfo.run("not-an-ip")
    assert result["status"] == "error"


@patch("analysis.ipinfo.socket.gethostbyaddr", side_effect=OSError)
def test_ipinfo_classifies_private_ip(mock_reverse):
    result = ipinfo.run("192.168.1.1")
    assert result["status"] == "success"
    assert result["data"]["is_private"] is True
    assert result["data"]["is_global"] is False


@patch("analysis.ipinfo.socket.gethostbyaddr", side_effect=OSError)
def test_ipinfo_classifies_loopback(mock_reverse):
    result = ipinfo.run("127.0.0.1")
    assert result["data"]["is_loopback"] is True
