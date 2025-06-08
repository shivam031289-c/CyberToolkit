"""
network/ping.py
----------------
Ping tool: sends ICMP echo requests to a target using the operating
system's native `ping` utility (no raw sockets / root privileges needed).

Responsibilities:
    - Accept and validate a target
    - Run the ping operation with a bounded timeout
    - Parse the raw output into structured statistics
    - Return a structured result (see utils.helpers.build_result)

This module does NOT print anything itself - the menu/display layer is
responsible for presenting the result to the user.
"""

import platform
import subprocess

from utils import validators, parser, helpers, logger

log = logger.get_logger("network.ping")

TOOL_NAME = "ping"


def _build_command(target: str, count: int, timeout: int) -> list:
    """Build the platform-appropriate ping command."""
    system = platform.system().lower()

    if system == "windows":
        # -n count, -w timeout(ms) per reply
        return ["ping", "-n", str(count), "-w", str(timeout * 1000), target]
    else:
        # Linux / macOS: -c count, -W timeout(s) per reply (Linux)
        # macOS uses -t for total timeout in seconds instead of -W
        if system == "darwin":
            return ["ping", "-c", str(count), "-t", str(timeout), target]
        return ["ping", "-c", str(count), "-W", str(timeout), target]


def run(target: str, count: int = 4, timeout: int = 4) -> dict:
    """
    Execute a ping against `target`.

    Args:
        target: hostname or IP address to ping.
        count: number of echo requests to send.
        timeout: per-reply timeout in seconds.

    Returns:
        A structured result dict.
    """
    target = (target or "").strip()

    if not validators.is_valid_target(target):
        log.warning("Invalid ping target rejected: %r", target)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=target,
            error="Invalid target. Provide a valid hostname or IP address.",
        )

    command = _build_command(target, count, timeout)
    log.info("Running ping against %s (count=%s, timeout=%s)", target, count, timeout)

    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout * count + 5,  # overall safety timeout
        )
    except FileNotFoundError:
        log.error("ping executable not found on this system")
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=target,
            error="The 'ping' utility was not found on this system.",
        )
    except subprocess.TimeoutExpired:
        log.error("ping operation timed out for target %s", target)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=target,
            error="Ping operation timed out.",
        )
    except Exception as exc:  # noqa: BLE001 - normalize any unexpected failure
        log.exception("Unexpected error while pinging %s", target)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=target,
            error=f"Unexpected error: {exc}",
        )

    raw_output = (completed.stdout or "") + (completed.stderr or "")
    stats = parser.parse_ping_output(raw_output)

    if completed.returncode != 0 and not stats:
        log.info("Ping to %s appears unreachable", target)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=target,
            error="Host is unreachable or did not respond.",
            data={"raw_output": raw_output.strip()},
        )

    data = {
        "requests_sent": count,
        "packet_loss_percent": stats.get("packet_loss_percent"),
        "rtt_min_ms": stats.get("rtt_min_ms"),
        "rtt_avg_ms": stats.get("rtt_avg_ms"),
        "rtt_max_ms": stats.get("rtt_max_ms"),
        "raw_output": raw_output.strip(),
    }

    log.info("Ping to %s completed successfully", target)
    return helpers.build_result(
        tool=TOOL_NAME,
        status="success",
        target=target,
        data=data,
    )
