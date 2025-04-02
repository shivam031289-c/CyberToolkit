"""
utils/validators.py
--------------------
Centralized input validation. Tools should validate user input through
these helpers instead of re-implementing validation logic themselves.
"""

import ipaddress
import re
import socket

_HOSTNAME_RE = re.compile(
    r"^(?=.{1,253}$)(?!-)[A-Za-z0-9-]{1,63}(?<!-)"
    r"(\.(?!-)[A-Za-z0-9-]{1,63}(?<!-))*$"
)

_URL_RE = re.compile(
    r"^(https?://)?"                          # optional scheme
    r"([A-Za-z0-9-]+\.)+[A-Za-z]{2,}"          # domain
    r"(:\d{1,5})?"                             # optional port
    r"(/.*)?$"                                 # optional path
)


def is_valid_ip(value: str) -> bool:
    """Return True if value is a valid IPv4 or IPv6 address."""
    try:
        ipaddress.ip_address(value)
        return True
    except (ValueError, TypeError):
        return False


def is_valid_hostname(value: str) -> bool:
    """Return True if value looks like a syntactically valid hostname/domain."""
    if not value or not isinstance(value, str):
        return False
    return bool(_HOSTNAME_RE.match(value.strip()))


def is_valid_target(value: str) -> bool:
    """Return True if value is either a valid IP address or hostname."""
    if not value:
        return False
    value = value.strip()
    return is_valid_ip(value) or is_valid_hostname(value)


def is_valid_url(value: str) -> bool:
    """Return True if value looks like a syntactically valid HTTP(S) URL."""
    if not value or not isinstance(value, str):
        return False
    return bool(_URL_RE.match(value.strip()))


def normalize_url(value: str) -> str:
    """Ensure a URL has an explicit scheme; defaults to https://."""
    value = value.strip()
    if not value.startswith(("http://", "https://")):
        value = "https://" + value
    return value


def is_valid_port(value) -> bool:
    """Return True if value is an integer-like port number in range 1-65535."""
    try:
        port = int(value)
        return 1 <= port <= 65535
    except (ValueError, TypeError):
        return False


def is_valid_port_range(start, end) -> bool:
    """Return True if start/end form a sane ascending port range."""
    return is_valid_port(start) and is_valid_port(end) and int(start) <= int(end)


def resolve_hostname(value: str):
    """
    Attempt to resolve a hostname to an IP address.
    Returns the resolved IP string, or None if resolution fails.
    Does not raise - callers should check for None.
    """
    try:
        return socket.gethostbyname(value)
    except socket.gaierror:
        return None


def is_non_empty_string(value) -> bool:
    return isinstance(value, str) and len(value.strip()) > 0


def is_valid_file_path_string(value) -> bool:
    """Basic sanity check for a file path string (non-empty, no null bytes)."""
    return is_non_empty_string(value) and "\x00" not in value
