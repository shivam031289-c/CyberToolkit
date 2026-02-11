"""
tests/test_loganalyzer.py
----------------------------
Unit tests for analysis.loganalyzer.
"""

import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analysis import loganalyzer


def test_loganalyzer_rejects_missing_file():
    result = loganalyzer.run("/nonexistent/path/to/file.log")
    assert result["status"] == "error"


def test_loganalyzer_counts_levels_correctly():
    content = (
        "2026-01-01 10:00:00 | INFO     | app | started\n"
        "2026-01-01 10:00:01 | WARNING  | app | low disk space\n"
        "2026-01-01 10:00:02 | ERROR    | app | connection failed\n"
        "2026-01-01 10:00:03 | ERROR    | app | retry failed\n"
        "2026-01-01 10:00:04 | INFO     | app | shutting down\n"
    )
    with tempfile.NamedTemporaryFile(mode="w", suffix=".log", delete=False) as f:
        f.write(content)
        path = f.name

    try:
        result = loganalyzer.run(path)
        assert result["status"] == "success"
        assert result["data"]["total_lines"] == 5
        assert result["data"]["level_counts"]["ERROR"] == 2
        assert result["data"]["level_counts"]["INFO"] == 2
        assert len(result["data"]["recent_errors"]) == 2
    finally:
        os.remove(path)
