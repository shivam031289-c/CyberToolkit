"""
tests/test_result_analyzer.py
--------------------------------
Unit tests for analysis.result_analyzer.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analysis import result_analyzer


def test_result_analyzer_rejects_empty_list():
    result = result_analyzer.run([])
    assert result["status"] == "error"


def test_result_analyzer_flags_high_packet_loss():
    ping_result = {
        "tool": "ping", "status": "success", "target": "10.0.0.5",
        "data": {"packet_loss_percent": 50},
    }
    result = result_analyzer.run([ping_result])
    assert result["status"] == "success"
    assert any("packet loss" in obs.lower() for obs in result["data"]["observations"])


def test_result_analyzer_flags_open_ports():
    scan_result = {
        "tool": "portscanner", "status": "success", "target": "10.0.0.5",
        "data": {"open_ports": [{"port": 22, "service": "SSH"}]},
    }
    result = result_analyzer.run([scan_result])
    assert any("open port" in obs.lower() for obs in result["data"]["observations"])


def test_result_analyzer_counts_by_status_and_tool():
    results = [
        {"tool": "ping", "status": "success", "data": {}},
        {"tool": "ping", "status": "error", "data": {}},
        {"tool": "dnslookup", "status": "success", "data": {}},
    ]
    result = result_analyzer.run(results)
    assert result["data"]["status_counts"] == {"success": 2, "error": 1}
    assert result["data"]["tool_counts"]["ping"] == 2
