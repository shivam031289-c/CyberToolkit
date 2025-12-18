"""
security/encoder.py
---------------------
Encoding tool: converts text between common representations
(Base64, Hex, URL encoding). This is representation conversion only -
it provides NO confidentiality and must never be described or used as
"encryption".
"""

import base64
import urllib.parse

from utils import validators, helpers, logger

log = logger.get_logger("security.encoder")

TOOL_NAME = "encoder"

SUPPORTED_FORMATS = ("base64", "hex", "url")


def run(text: str, fmt: str) -> dict:
    if not validators.is_non_empty_string(text):
        return helpers.build_result(
            tool=TOOL_NAME, status="error", error="Input text cannot be empty.",
        )

    fmt = (fmt or "").strip().lower()
    if fmt not in SUPPORTED_FORMATS:
        return helpers.build_result(
            tool=TOOL_NAME, status="error",
            error=f"Unsupported format '{fmt}'. Supported: {', '.join(SUPPORTED_FORMATS)}",
        )

    log.info("Encoding text (len=%d) as %s", len(text), fmt)

    try:
        if fmt == "base64":
            encoded = base64.b64encode(text.encode("utf-8")).decode("ascii")
        elif fmt == "hex":
            encoded = text.encode("utf-8").hex()
        elif fmt == "url":
            encoded = urllib.parse.quote(text, safe="")
    except Exception as exc:  # noqa: BLE001
        log.exception("Unexpected error encoding text")
        return helpers.build_result(
            tool=TOOL_NAME, status="error", error=f"Unexpected error: {exc}",
        )

    return helpers.build_result(
        tool=TOOL_NAME,
        status="success",
        data={"format": fmt, "input_length": len(text), "encoded": encoded},
    )
