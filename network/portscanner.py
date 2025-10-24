"""
network/portscanner.py
------------------------
Basic TCP connect-scan port scanner.

Intended use: identifying open/reachable services on systems you own,
local lab environments, or targets you are explicitly authorized to
test. This module intentionally:
    - defaults to a conservative, bounded port range
    - uses simple TCP connect() calls (no stealth/SYN scanning, no
      spoofing, no evasion techniques)
    - never runs unattended against arbitrary input without validation

It is the CALLER's / USER's responsibility to ensure they have proper
authorization before scanning any target that is not their own.
"""

import socket

from utils import validators, helpers, logger

log = logger.get_logger("network.portscanner")

TOOL_NAME = "portscanner"

MAX_PORTS_PER_SCAN = 1024  # hard ceiling to keep scans conservative/fast

COMMON_PORT_NAMES = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
    80: "HTTP", 110: "POP3", 143: "IMAP", 443: "HTTPS", 445: "SMB",
    3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL", 8080: "HTTP-Alt",
}


def _scan_port(ip: str, port: int, timeout: float) -> bool:
    """Return True if the TCP port is open (accepts a connection)."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        try:
            result = sock.connect_ex((ip, port))
            return result == 0
        except OSError:
            return False


def run(target: str, start_port: int = 1, end_port: int = 1024,
         timeout: float = 0.6) -> dict:
    target = (target or "").strip()

    if not validators.is_valid_target(target):
        log.warning("Invalid port scan target rejected: %r", target)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=target,
            error="Invalid target. Provide a valid hostname or IP address.",
        )

    if not validators.is_valid_port_range(start_port, end_port):
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=target,
            error="Invalid port range.",
        )

    port_count = end_port - start_port + 1
    if port_count > MAX_PORTS_PER_SCAN:
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=target,
            error=(
                f"Port range too large ({port_count} ports). "
                f"Maximum allowed per scan is {MAX_PORTS_PER_SCAN}."
            ),
        )

    ip = validators.resolve_hostname(target) if not validators.is_valid_ip(target) else target
    if not ip:
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=target,
            error="Could not resolve target to an IP address.",
        )

    log.info("Starting port scan on %s (%s) ports %d-%d",
              target, ip, start_port, end_port)

    open_ports = []
    for port in range(start_port, end_port + 1):
        if _scan_port(ip, port, timeout):
            service = COMMON_PORT_NAMES.get(port, "unknown")
            open_ports.append({"port": port, "service": service})

    log.info("Port scan on %s complete. %d open ports found.", target, len(open_ports))

    return helpers.build_result(
        tool=TOOL_NAME,
        status="success",
        target=target,
        data={
            "resolved_ip": ip,
            "scanned_range": f"{start_port}-{end_port}",
            "open_port_count": len(open_ports),
            "open_ports": open_ports,
        },
    )
