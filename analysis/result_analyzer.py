"""
analysis/result_analyzer.py
-----------------------------
Result analyzer: takes one or more structured tool results (the standard
result-contract dicts produced by every tool) and produces a higher-level
summary - counts by status, counts by tool, and simple flagged
observations (e.g. expiring SSL certs, high packet loss, open ports).

This is intentionally generic: it inspects the shape of `data` rather
than importing every individual tool module.
"""

from collections import Counter

from utils import helpers, logger

log = logger.get_logger("analysis.result_analyzer")

TOOL_NAME = "result_analyzer"

SSL_EXPIRY_WARNING_DAYS = 30
PACKET_LOSS_WARNING_PERCENT = 20


def _observations_for(result: dict) -> list:
    observations = []
    tool = result.get("tool")
    data = result.get("data") or {}

    if result.get("status") != "success":
        return observations

    if tool == "sslchecker":
        days = data.get("days_remaining")
        if isinstance(days, int):
            if days < 0:
                observations.append(f"Certificate for {result.get('target')} has EXPIRED.")
            elif days <= SSL_EXPIRY_WARNING_DAYS:
                observations.append(
                    f"Certificate for {result.get('target')} expires soon ({days} days)."
                )

    if tool == "ping":
        loss = data.get("packet_loss_percent")
        if isinstance(loss, (int, float)) and loss >= PACKET_LOSS_WARNING_PERCENT:
            observations.append(
                f"High packet loss to {result.get('target')}: {loss}%."
            )

    if tool == "portscanner":
        open_ports = data.get("open_ports") or []
        if open_ports:
            port_list = ", ".join(str(p["port"]) for p in open_ports)
            observations.append(
                f"{len(open_ports)} open port(s) found on {result.get('target')}: {port_list}."
            )

    if tool == "passwordchecker":
        rating = data.get("strength_rating")
        if rating in ("very weak", "weak"):
            observations.append(f"Password strength rated '{rating}'.")

    return observations


def run(results: list) -> dict:
    if not isinstance(results, list) or not results:
        return helpers.build_result(
            tool=TOOL_NAME, status="error",
            error="At least one result must be provided for analysis.",
        )

    log.info("Analyzing %d result(s)", len(results))

    status_counts = Counter(r.get("status", "unknown") for r in results)
    tool_counts = Counter(r.get("tool", "unknown") for r in results)

    observations = []
    for result in results:
        observations.extend(_observations_for(result))

    log.info("Result analysis complete: %d observation(s) flagged", len(observations))

    return helpers.build_result(
        tool=TOOL_NAME,
        status="success",
        data={
            "total_results": len(results),
            "status_counts": dict(status_counts),
            "tool_counts": dict(tool_counts),
            "observations": observations,
        },
    )
