"""
network/networkinginfo.py
---------------------------
Local networking info tool: reports the machine's hostname, local IP
address(es) and basic connectivity info. Uses only the standard library,
so results are intentionally modest (a dedicated package like `psutil`
would be needed for full per-interface details).
"""

import socket

from utils import helpers, logger

log = logger.get_logger("network.networkinginfo")

TOOL_NAME = "networkinginfo"


def _get_primary_local_ip():
    """
    Determine the local IP address most likely used for outbound traffic,
    without actually sending any data (UDP connect() does not transmit
    packets, it only sets up routing).
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        ip = sock.getsockname()[0]
    except OSError:
        ip = "127.0.0.1"
    finally:
        sock.close()
    return ip


def run() -> dict:
    log.info("Gathering local networking info")

    try:
        hostname = socket.gethostname()
        fqdn = socket.getfqdn()
        primary_ip = _get_primary_local_ip()

        try:
            all_ips = sorted(set(
                info[4][0] for info in socket.getaddrinfo(hostname, None)
            ))
        except socket.gaierror:
            all_ips = [primary_ip]

    except Exception as exc:  # noqa: BLE001
        log.exception("Unexpected error gathering networking info")
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            error=f"Unexpected error: {exc}",
        )

    log.info("Networking info gathered for host %s", hostname)
    return helpers.build_result(
        tool=TOOL_NAME,
        status="success",
        data={
            "hostname": hostname,
            "fqdn": fqdn,
            "primary_local_ip": primary_ip,
            "known_local_ips": all_ips,
        },
    )
