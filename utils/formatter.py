"""
utils/formatter.py
-------------------
Consistent console presentation for tool results. Tools themselves should
NOT print directly - they return structured results, and the menu/display
layer formats them using these helpers.
"""

import json

LINE_WIDTH = 60


def hr(char: str = "-") -> str:
    return char * LINE_WIDTH


def title(text: str) -> str:
    return f"\n{hr('=')}\n {text}\n{hr('=')}"


def section(text: str) -> str:
    return f"\n{text}\n{hr('-')}"


def key_value(key: str, value) -> str:
    return f"  {key:<20}: {value}"


def format_result(result: dict) -> str:
    """
    Render a standard tool result dict (see docs/result contract) into a
    clean, human-readable block for console output.
    """
    lines = []
    tool = result.get("tool", "unknown-tool")
    status = result.get("status", "unknown")

    lines.append(title(f"{tool.upper()} RESULT"))
    lines.append(key_value("Status", status.upper()))

    if result.get("target"):
        lines.append(key_value("Target", result["target"]))
    if result.get("timestamp"):
        lines.append(key_value("Timestamp", result["timestamp"]))

    if status == "success":
        data = result.get("data", {})
        if isinstance(data, dict):
            lines.append(section("Details"))
            for k, v in data.items():
                lines.append(key_value(k, _format_value(v)))
        else:
            lines.append(section("Details"))
            lines.append(f"  {data}")
    else:
        lines.append(key_value("Error", result.get("error", "Unknown error")))

    lines.append(hr())
    return "\n".join(lines)


def _format_value(value):
    if isinstance(value, (list, tuple)):
        if not value:
            return "-"
        return "\n" + "\n".join(f"      - {item}" for item in value)
    if isinstance(value, dict):
        return "\n" + json.dumps(value, indent=6, ensure_ascii=False)
    return value


def format_error(message: str) -> str:
    return f"\n[!] Error: {message}\n"


def format_menu(title_text: str, options: list) -> str:
    """
    options: list of (key, label) tuples.
    """
    lines = [title(title_text)]
    for key, label in options:
        lines.append(f"  [{key}] {label}")
    lines.append(hr())
    return "\n".join(lines)
