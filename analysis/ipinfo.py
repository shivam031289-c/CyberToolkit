"""
analysis/ipinfo.py
--------------------
IP info tool: classifies an IP address (private/public/loopback/
multicast/etc.) and attempts a reverse DNS lookup. Uses only the
standard library - no external geolocation API calls, so this stays
fast, offline-friendly, and free of third-party data-sharing concerns.
"""

import ipaddress
import socket

from utils import validators, helpers, logger

log = logger.get_logger("analysis.ipinfo")

TOOL_NAME = "ipinfo"


def _classify(ip_obj) -> dict:
    return {
        "version": ip_obj.version,
        "is_private": ip_obj.is_private,
        "is_loopback": ip_obj.is_loopback,
        "is_multicast": ip_obj.is_multicast,
        "is_link_local": ip_obj.is_link_local,
        "is_reserved": ip_obj.is_reserved,
        "is_unspecified": ip_obj.is_unspecified,
        "is_global": ip_obj.is_global,
    }


def run(ip_address: str) -> dict:
    ip_address = (ip_address or "").strip()

    if not validators.is_valid_ip(ip_address):
        log.warning("Invalid IP rejected: %r", ip_address)
        return helpers.build_result(
            tool=TOOL_NAME, status="error", target=ip_address,
            error="Invalid IP address.",
        )

    log.info("Analyzing IP address %s", ip_address)

    ip_obj = ipaddress.ip_address(ip_address)
    classification = _classify(ip_obj)

    reverse_dns = None
    try:
        reverse_dns = socket.gethostbyaddr(ip_address)[0]
    except (socket.herror, socket.gaierror):
        reverse_dns = None
    except Exception:  # noqa: BLE001
        reverse_dns = None

    log.info("IP analysis complete for %s (global=%s)", ip_address, classification["is_global"])

    return helpers.build_result(
        tool=TOOL_NAME,
        status="success",
        target=ip_address,
        data={
            **classification,
            "reverse_dns": reverse_dns,
        },
    )
