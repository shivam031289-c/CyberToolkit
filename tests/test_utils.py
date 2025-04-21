"""
tests/test_utils.py
---------------------
Unit tests for utils.helpers and utils.parser.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils import helpers, parser


def test_build_result_success_shape():
    result = helpers.build_result(
        tool="ping", status="success", target="example.com", data={"a": 1}
    )
    assert result["tool"] == "ping"
    assert result["status"] == "success"
    assert result["target"] == "example.com"
    assert result["data"] == {"a": 1}
    assert result["error"] is None
    assert "timestamp" in result


def test_build_result_error_shape():
    result = helpers.build_result(tool="ping", status="error", error="boom")
    assert result["status"] == "error"
    assert result["error"] == "boom"
    assert result["data"] == {}


def test_build_result_rejects_invalid_status():
    try:
        helpers.build_result(tool="ping", status="weird")
        assert False, "expected ValueError"
    except ValueError:
        pass


def test_now_timestamp_format():
    ts = helpers.now_timestamp()
    assert isinstance(ts, str)
    assert len(ts) > 0


def test_parse_ping_output_linux_style():
    raw = (
        "PING example.com (93.184.216.34): 56 data bytes\n"
        "64 bytes from 93.184.216.34: icmp_seq=0 ttl=56 time=11.2 ms\n"
        "--- example.com ping statistics ---\n"
        "4 packets transmitted, 4 packets received, 0.0% packet loss\n"
        "round-trip min/avg/max/stddev = 10.1/12.3/15.0/1.2 ms\n"
    )
    stats = parser.parse_ping_output(raw)
    assert stats["packet_loss_percent"] == 0.0
    assert stats["rtt_avg_ms"] == 12.3


def test_parse_ping_output_handles_empty():
    assert parser.parse_ping_output("") == {}


def test_split_lines():
    raw = "line one\n\n  line two  \n"
    assert parser.split_lines(raw) == ["line one", "line two"]


def test_parse_http_headers_normalizes_keys():
    headers = parser.parse_http_headers({"Content-Type": "text/html"})
    assert headers == {"Content-Type": "text/html"}
