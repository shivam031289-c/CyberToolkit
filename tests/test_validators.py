"""
tests/test_validators.py
--------------------------
Unit tests for utils.validators.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils import validators


def test_is_valid_ip_accepts_ipv4():
    assert validators.is_valid_ip("192.168.1.1") is True


def test_is_valid_ip_accepts_ipv6():
    assert validators.is_valid_ip("::1") is True


def test_is_valid_ip_rejects_garbage():
    assert validators.is_valid_ip("not-an-ip") is False
    assert validators.is_valid_ip("999.999.999.999") is False


def test_is_valid_hostname_accepts_domain():
    assert validators.is_valid_hostname("example.com") is True
    assert validators.is_valid_hostname("sub.example.co.in") is True


def test_is_valid_hostname_rejects_bad_input():
    assert validators.is_valid_hostname("") is False
    assert validators.is_valid_hostname("-bad-.com") is False
    assert validators.is_valid_hostname("has spaces.com") is False


def test_is_valid_target_accepts_ip_or_hostname():
    assert validators.is_valid_target("8.8.8.8") is True
    assert validators.is_valid_target("example.com") is True
    assert validators.is_valid_target("") is False


def test_is_valid_url():
    assert validators.is_valid_url("https://example.com") is True
    assert validators.is_valid_url("example.com/path") is True
    assert validators.is_valid_url("not a url") is False


def test_normalize_url_adds_scheme():
    assert validators.normalize_url("example.com") == "https://example.com"
    assert validators.normalize_url("http://example.com") == "http://example.com"


def test_is_valid_port():
    assert validators.is_valid_port(80) is True
    assert validators.is_valid_port("443") is True
    assert validators.is_valid_port(0) is False
    assert validators.is_valid_port(70000) is False
    assert validators.is_valid_port("abc") is False


def test_is_valid_port_range():
    assert validators.is_valid_port_range(1, 1024) is True
    assert validators.is_valid_port_range(1024, 1) is False


def test_is_non_empty_string():
    assert validators.is_non_empty_string("hello") is True
    assert validators.is_non_empty_string("   ") is False
    assert validators.is_non_empty_string(123) is False
