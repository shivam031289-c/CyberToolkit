"""
tests/test_dnslookup.py
-------------------------
Unit tests for network.dnslookup, using mocks so no real DNS queries
are made during testing.
"""

import os
import sys
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import socket
from network import dnslookup


def test_dnslookup_rejects_invalid_target():
    result = dnslookup.run("not a valid host!!")
    assert result["status"] == "error"
    assert result["tool"] == "dnslookup"


@patch("network.dnslookup.socket.getfqdn")
@patch("network.dnslookup.socket.getaddrinfo")
def test_dnslookup_success(mock_getaddrinfo, mock_getfqdn):
    mock_getaddrinfo.return_value = [
        (socket.AF_INET, None, None, "", ("93.184.216.34", 0)),
        (socket.AF_INET6, None, None, "", ("2606:2800:220:1:248:1893:25c8:1946", 0, 0, 0)),
    ]
    mock_getfqdn.return_value = "example.com"

    result = dnslookup.run("example.com")

    assert result["status"] == "success"
    assert result["data"]["ipv4_addresses"] == ["93.184.216.34"]
    assert "2606:2800:220:1:248:1893:25c8:1946" in result["data"]["ipv6_addresses"]
    assert result["data"]["canonical_name"] == "example.com"


@patch("network.dnslookup.socket.getaddrinfo", side_effect=socket.gaierror("Name or service not known"))
def test_dnslookup_resolution_failure(mock_getaddrinfo):
    result = dnslookup.run("this-domain-should-not-exist-xyz.invalid")
    assert result["status"] == "error"
    assert "resolve" in result["error"].lower()
