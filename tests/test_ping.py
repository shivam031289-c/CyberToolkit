"""
tests/test_ping.py
--------------------
Unit tests for network.ping.

Real network calls are avoided by mocking subprocess.run, so these tests
run reliably offline / in CI as well as validating the invalid-input
path which needs no mocking at all.
"""

import os
import sys
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from network import ping


def test_ping_rejects_invalid_target():
    result = ping.run("not a valid target!!")
    assert result["status"] == "error"
    assert result["tool"] == "ping"
    assert "Invalid target" in result["error"]


def test_ping_rejects_empty_target():
    result = ping.run("")
    assert result["status"] == "error"


@patch("network.ping.subprocess.run")
def test_ping_success_parses_stats(mock_run):
    mock_completed = MagicMock()
    mock_completed.returncode = 0
    mock_completed.stdout = (
        "PING example.com (93.184.216.34): 56 data bytes\n"
        "64 bytes from 93.184.216.34: icmp_seq=0 ttl=56 time=11.2 ms\n"
        "--- example.com ping statistics ---\n"
        "4 packets transmitted, 4 packets received, 0.0% packet loss\n"
        "round-trip min/avg/max/stddev = 10.1/12.3/15.0/1.2 ms\n"
    )
    mock_completed.stderr = ""
    mock_run.return_value = mock_completed

    result = ping.run("example.com", count=4, timeout=4)

    assert result["status"] == "success"
    assert result["tool"] == "ping"
    assert result["target"] == "example.com"
    assert result["data"]["packet_loss_percent"] == 0.0
    assert result["data"]["rtt_avg_ms"] == 12.3


@patch("network.ping.subprocess.run")
def test_ping_unreachable_host_returns_error(mock_run):
    mock_completed = MagicMock()
    mock_completed.returncode = 1
    mock_completed.stdout = "Request timed out.\n"
    mock_completed.stderr = ""
    mock_run.return_value = mock_completed

    result = ping.run("10.255.255.1", count=1, timeout=1)

    assert result["status"] == "error"
    assert "unreachable" in result["error"].lower() or "not respond" in result["error"].lower()


@patch("network.ping.subprocess.run", side_effect=FileNotFoundError)
def test_ping_missing_executable(mock_run):
    result = ping.run("example.com")
    assert result["status"] == "error"
    assert "ping" in result["error"].lower()
