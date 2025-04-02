"""
utils/helpers.py
-----------------
Genuinely generic, reusable helper functions used across multiple layers
of the application. This is deliberately kept small - if a helper is only
used by one tool, it belongs in that tool's module instead.
"""

import datetime
import sys

import config


def now_timestamp() -> str:
    """Return the current time formatted per config.DATE_FORMAT."""
    return datetime.datetime.now().strftime(config.DATE_FORMAT)


def build_result(tool: str, status: str, target: str = None,
                  data: dict = None, error: str = None) -> dict:
    """
    Build a result dictionary following the application-wide result
    contract so every tool returns a predictable shape:

        {
            "tool": "ping",
            "status": "success" | "error",
            "target": "example.com",
            "timestamp": "...",
            "data": {...},
            "error": None
        }
    """
    if status not in ("success", "error"):
        raise ValueError("status must be 'success' or 'error'")

    return {
        "tool": tool,
        "status": status,
        "target": target,
        "timestamp": now_timestamp(),
        "data": data or {},
        "error": error,
    }


def clear_screen():
    """Best-effort clear of the terminal screen (no-op if unsupported)."""
    import os
    os.system("cls" if sys.platform.startswith("win") else "clear")


def confirm(prompt: str) -> bool:
    """Ask the user a yes/no question. Returns True only for 'y'/'yes'."""
    answer = input(f"{prompt} (y/N): ").strip().lower()
    return answer in ("y", "yes")


def safe_input(prompt: str) -> str:
    """
    Wrapper around input() that gracefully handles Ctrl+C / Ctrl+D instead
    of letting a raw traceback reach the user.
    """
    try:
        return input(prompt).strip()
    except (KeyboardInterrupt, EOFError):
        print("\n[!] Input cancelled.")
        return ""


def chunked(iterable, size):
    """Yield successive chunks of `size` from `iterable`."""
    chunk = []
    for item in iterable:
        chunk.append(item)
        if len(chunk) == size:
            yield chunk
            chunk = []
    if chunk:
        yield chunk
