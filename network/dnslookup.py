"""
network/dnslookup.py
---------------------
DNS lookup tool: resolves a hostname to its associated IP addresses using
the standard library's socket module. Provides forward lookups (A/AAAA
style resolution). No external dependencies required.
"""

import socket

from utils import validators, helpers, logger

log = logger.get_logger("network.dnslookup")

TOOL_NAME = "dnslookup"


def run(target: str) -> dict:
    target = (target or "").strip()

    if not validators.is_valid_hostname(target) and not validators.is_valid_ip(target):
        log.warning("Invalid DNS lookup target rejected: %r", target)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=target,
            error="Invalid target. Provide a valid hostname or IP address.",
        )

    log.info("Running DNS lookup for %s", target)

    try:
        # getaddrinfo gives us all resolvable addresses (IPv4 + IPv6)
        infos = socket.getaddrinfo(target, None)
    except socket.gaierror as exc:
        log.info("DNS lookup failed for %s: %s", target, exc)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=target,
            error=f"Could not resolve host: {exc.strerror if hasattr(exc, 'strerror') else exc}",
        )
    except Exception as exc:  # noqa: BLE001
        log.exception("Unexpected error during DNS lookup for %s", target)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=target,
            error=f"Unexpected error: {exc}",
        )

    ipv4_addresses = sorted({info[4][0] for info in infos if info[0] == socket.AF_INET})
    ipv6_addresses = sorted({info[4][0] for info in infos if info[0] == socket.AF_INET6})

    try:
        canonical_name = socket.getfqdn(target)
    except Exception:  # noqa: BLE001
        canonical_name = target

    log.info("DNS lookup for %s resolved %d IPv4 / %d IPv6 addresses",
              target, len(ipv4_addresses), len(ipv6_addresses))

    return helpers.build_result(
        tool=TOOL_NAME,
        status="success",
        target=target,
        data={
            "canonical_name": canonical_name,
            "ipv4_addresses": ipv4_addresses,
            "ipv6_addresses": ipv6_addresses,
        },
    )
