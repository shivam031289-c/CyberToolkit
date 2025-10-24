"""
network/traceroute.py
----------------------
Traceroute tool: uses the OS-native traceroute/tracert utility to map the
network path to a target. Output format differs by platform, so results
are returned largely as parsed line-by-line hops plus raw output.
"""

import platform
import subprocess

from utils import validators, helpers, logger

log = logger.get_logger("network.traceroute")

TOOL_NAME = "traceroute"


def _build_command(target: str, max_hops: int) -> list:
    system = platform.system().lower()
    if system == "windows":
        return ["tracert", "-h", str(max_hops), target]
    return ["traceroute", "-m", str(max_hops), target]


def run(target: str, max_hops: int = 30, timeout: int = 30) -> dict:
    target = (target or "").strip()

    if not validators.is_valid_target(target):
        log.warning("Invalid traceroute target rejected: %r", target)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=target,
            error="Invalid target. Provide a valid hostname or IP address.",
        )

    command = _build_command(target, max_hops)
    log.info("Running traceroute against %s (max_hops=%s)", target, max_hops)

    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except FileNotFoundError:
        log.error("traceroute/tracert executable not found on this system")
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=target,
            error="The 'traceroute' (or 'tracert') utility was not found on this system.",
        )
    except subprocess.TimeoutExpired:
        log.error("traceroute operation timed out for target %s", target)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=target,
            error="Traceroute operation timed out.",
        )
    except Exception as exc:  # noqa: BLE001
        log.exception("Unexpected error while tracerouting %s", target)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=target,
            error=f"Unexpected error: {exc}",
        )

    raw_output = (completed.stdout or "") + (completed.stderr or "")
    hops = [line.strip() for line in raw_output.splitlines() if line.strip()]

    log.info("Traceroute to %s completed with %d output lines", target, len(hops))
    return helpers.build_result(
        tool=TOOL_NAME,
        status="success",
        target=target,
        data={
            "max_hops": max_hops,
            "hop_count": max(0, len(hops) - 1),  # rough estimate, header line included
            "hops": hops,
        },
    )
