"""
tests/test_portscanner.py
----------------------------
Unit tests for network.portscanner. The actual TCP connect calls are
mocked so tests never touch the real network.
"""

import os
import sys
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from network import portscanner


def test_portscanner_rejects_invalid_target():
    result = portscanner.run("not a valid host!!", 1, 100)
    assert result["status"] == "error"


def test_portscanner_rejects_invalid_port_range():
    result = portscanner.run("127.0.0.1", 100, 1)  # end before start
    assert result["status"] == "error"
    assert "range" in result["error"].lower()


def test_portscanner_rejects_oversized_range():
    result = portscanner.run("127.0.0.1", 1, 5000)
    assert result["status"] == "error"
    assert "too large" in result["error"].lower()


@patch("network.portscanner._scan_port")
@patch("network.portscanner.validators.resolve_hostname")
def test_portscanner_success_finds_open_ports(mock_resolve, mock_scan_port):
    mock_resolve.return_value = "127.0.0.1"

    def fake_scan(ip, port, timeout):
        return port in (22, 80)

    mock_scan_port.side_effect = fake_scan

    result = portscanner.run("localhost", 1, 100)

    assert result["status"] == "success"
    open_ports = {p["port"] for p in result["data"]["open_ports"]}
    assert open_ports == {22, 80}
    assert result["data"]["open_port_count"] == 2


@patch("network.portscanner._scan_port", return_value=True)
def test_portscanner_works_directly_with_ip(mock_scan_port):
    result = portscanner.run("127.0.0.1", 80, 80)
    assert result["status"] == "success"
    assert result["data"]["resolved_ip"] == "127.0.0.1"
    assert result["data"]["open_port_count"] == 1
