"""
tests/test_sslchecker.py
---------------------------
Unit tests for network.sslchecker. TLS socket connections are mocked so
tests never touch the real network.
"""

import os
import sys
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from network import sslchecker


def test_sslchecker_rejects_invalid_host():
    result = sslchecker.run("not a valid host!!")
    assert result["status"] == "error"


def test_sslchecker_strips_scheme_from_url_input():
    # Should not error out purely due to https:// prefix / trailing path;
    # invalid target check happens after stripping.
    with patch("network.sslchecker.socket.create_connection") as mock_conn:
        mock_conn.side_effect = OSError("connection refused")
        result = sslchecker.run("https://example.com/path")
        assert result["target"] == "example.com"


@patch("network.sslchecker.ssl.create_default_context")
@patch("network.sslchecker.socket.create_connection")
def test_sslchecker_success(mock_create_connection, mock_context_factory):
    mock_ssock = MagicMock()
    mock_ssock.getpeercert.return_value = {
        "subject": ((("commonName", "example.com"),),),
        "issuer": ((("commonName", "Test CA"),),),
        "notBefore": "Jan 1 00:00:00 2026 GMT",
        "notAfter": "Jan 1 00:00:00 2027 GMT",
        "subjectAltName": (("DNS", "example.com"), ("DNS", "www.example.com")),
    }
    mock_ssock.cipher.return_value = ("TLS_AES_128_GCM_SHA256", "TLSv1.3", 128)
    mock_ssock.version.return_value = "TLSv1.3"

    mock_context = MagicMock()
    mock_context.wrap_socket.return_value.__enter__.return_value = mock_ssock
    mock_context_factory.return_value = mock_context

    mock_sock = MagicMock()
    mock_create_connection.return_value.__enter__.return_value = mock_sock

    result = sslchecker.run("example.com")

    assert result["status"] == "success"
    assert result["data"]["common_name"] == "example.com"
    assert result["data"]["issuer"] == "Test CA"
    assert "example.com" in result["data"]["subject_alt_names"]
    assert result["data"]["tls_version"] == "TLSv1.3"


@patch("network.sslchecker.socket.create_connection", side_effect=OSError("refused"))
def test_sslchecker_connection_failure(mock_create_connection):
    result = sslchecker.run("example.com")
    assert result["status"] == "error"
    assert "connect" in result["error"].lower()
