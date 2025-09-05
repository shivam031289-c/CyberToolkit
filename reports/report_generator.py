"""
reports/report_generator.py
-----------------------------
Generates human-readable text reports from one or more structured tool
results. Reports are written to config.REPORTS_DIR and are kept separate
from source code (they are runtime-generated artifacts).
"""

import os

import config
from utils import helpers, formatter, logger

log = logger.get_logger("reports.report_generator")


def generate_report(results, report_name: str = None) -> str:
    """
    Build a text report from a single result dict or a list of result
    dicts, write it to disk, and return the path to the generated file.
    """
    if isinstance(results, dict):
        results = [results]

    if not results:
        raise ValueError("At least one result is required to generate a report.")

    timestamp = helpers.now_timestamp().replace(":", "-").replace(" ", "_")
    report_name = report_name or f"report_{timestamp}.txt"
    report_path = os.path.join(config.REPORTS_DIR, report_name)

    lines = [
        f"{config.APP_NAME} v{config.APP_VERSION} - Report",
        f"Generated: {helpers.now_timestamp()}",
        f"Number of results: {len(results)}",
        "=" * 60,
    ]

    for result in results:
        lines.append(formatter.format_result(result))

    content = "\n".join(lines)

    os.makedirs(config.REPORTS_DIR, exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(content)

    log.info("Report generated: %s (%d result(s))", report_path, len(results))
    return report_path
