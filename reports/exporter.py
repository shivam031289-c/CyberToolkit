"""
reports/exporter.py
---------------------
Export layer: writes structured tool results to machine-readable /
shareable files (JSON, CSV, TXT) under config.EXPORTS_DIR.
"""

import csv
import json
import os

import config
from utils import helpers, logger

log = logger.get_logger("reports.exporter")


def _resolve_path(export_name: str, fmt: str) -> str:
    if not export_name:
        timestamp = helpers.now_timestamp().replace(":", "-").replace(" ", "_")
        export_name = f"export_{timestamp}"
    if not export_name.endswith(f".{fmt}"):
        export_name = f"{export_name}.{fmt}"
    return os.path.join(config.EXPORTS_DIR, export_name)


def export_json(results, export_name: str = None) -> str:
    if isinstance(results, dict):
        results = [results]
    path = _resolve_path(export_name, "json")
    os.makedirs(config.EXPORTS_DIR, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False, default=str)
    log.info("Exported %d result(s) to JSON: %s", len(results), path)
    return path


def export_csv(results, export_name: str = None) -> str:
    if isinstance(results, dict):
        results = [results]
    path = _resolve_path(export_name, "csv")
    os.makedirs(config.EXPORTS_DIR, exist_ok=True)

    fieldnames = ["tool", "status", "target", "timestamp", "data", "error"]
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for result in results:
            row = dict(result)
            row["data"] = json.dumps(row.get("data", {}), ensure_ascii=False, default=str)
            writer.writerow(row)

    log.info("Exported %d result(s) to CSV: %s", len(results), path)
    return path


def export_txt(results, export_name: str = None) -> str:
    from utils import formatter  # local import avoids circular import at module load

    if isinstance(results, dict):
        results = [results]
    path = _resolve_path(export_name, "txt")
    os.makedirs(config.EXPORTS_DIR, exist_ok=True)

    with open(path, "w", encoding="utf-8") as f:
        for result in results:
            f.write(formatter.format_result(result))
            f.write("\n")

    log.info("Exported %d result(s) to TXT: %s", len(results), path)
    return path


EXPORTERS = {
    "json": export_json,
    "csv": export_csv,
    "txt": export_txt,
}


def export(results, fmt: str, export_name: str = None) -> str:
    fmt = (fmt or "").lower()
    if fmt not in EXPORTERS:
        raise ValueError(
            f"Unsupported export format '{fmt}'. Supported: {', '.join(EXPORTERS)}"
        )
    return EXPORTERS[fmt](results, export_name)
