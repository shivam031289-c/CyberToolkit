"""
analysis/loganalyzer.py
-------------------------
Log analyzer tool: reads a text log file and produces a summary -
line counts, level counts (INFO/WARNING/ERROR/CRITICAL), and the most
recent error-level lines. Works on any plain-text log, not just
CyberToolkit's own logs.
"""

import os
import re
from collections import Counter

from utils import validators, helpers, logger

log = logger.get_logger("analysis.loganalyzer")

TOOL_NAME = "loganalyzer"

LEVEL_PATTERN = re.compile(r"\b(DEBUG|INFO|WARNING|ERROR|CRITICAL)\b")
MAX_RECENT_ERRORS = 10
MAX_FILE_SIZE_BYTES = 50 * 1024 * 1024  # 50 MB safety ceiling


def run(file_path: str) -> dict:
    if not validators.is_valid_file_path_string(file_path):
        return helpers.build_result(
            tool=TOOL_NAME, status="error", error="Invalid file path.",
        )

    if not os.path.isfile(file_path):
        log.warning("Log file not found: %s", file_path)
        return helpers.build_result(
            tool=TOOL_NAME, status="error", target=file_path,
            error="File not found.",
        )

    if os.path.getsize(file_path) > MAX_FILE_SIZE_BYTES:
        return helpers.build_result(
            tool=TOOL_NAME, status="error", target=file_path,
            error="File is too large to analyze (limit 50 MB).",
        )

    log.info("Analyzing log file %s", file_path)

    level_counts = Counter()
    recent_errors = []
    total_lines = 0

    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                total_lines += 1
                match = LEVEL_PATTERN.search(line)
                if match:
                    level = match.group(1)
                    level_counts[level] += 1
                    if level in ("ERROR", "CRITICAL"):
                        recent_errors.append(line.strip())
    except PermissionError:
        log.error("Permission denied reading log file %s", file_path)
        return helpers.build_result(
            tool=TOOL_NAME, status="error", target=file_path,
            error="Permission denied while reading file.",
        )
    except Exception as exc:  # noqa: BLE001
        log.exception("Unexpected error analyzing log file %s", file_path)
        return helpers.build_result(
            tool=TOOL_NAME, status="error", target=file_path,
            error=f"Unexpected error: {exc}",
        )

    recent_errors = recent_errors[-MAX_RECENT_ERRORS:]

    log.info("Log analysis complete for %s: %d lines, %d error-level entries",
              file_path, total_lines, level_counts.get("ERROR", 0) + level_counts.get("CRITICAL", 0))

    return helpers.build_result(
        tool=TOOL_NAME,
        status="success",
        target=file_path,
        data={
            "total_lines": total_lines,
            "level_counts": dict(level_counts),
            "recent_errors": recent_errors,
        },
    )
