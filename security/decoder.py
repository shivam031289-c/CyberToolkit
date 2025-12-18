"""
security/decoder.py
---------------------
Decoding tool: converts text back from common representations
(Base64, Hex, URL encoding) to plain text. Counterpart to encoder.py.
"""

import base64
import binascii
import urllib.parse

from utils import validators, helpers, logger

log = logger.get_logger("security.decoder")

TOOL_NAME = "decoder"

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

    log.info("Decoding text (len=%d) from %s", len(text), fmt)

    try:
        if fmt == "base64":
            decoded = base64.b64decode(text.strip(), validate=True).decode("utf-8")
        elif fmt == "hex":
            decoded = bytes.fromhex(text.strip()).decode("utf-8")
        elif fmt == "url":
            decoded = urllib.parse.unquote(text)
    except (binascii.Error, ValueError) as exc:
        log.info("Decoding failed - malformed input for format %s: %s", fmt, exc)
        return helpers.build_result(
            tool=TOOL_NAME, status="error",
            error=f"Could not decode input as {fmt}: malformed input.",
        )
    except UnicodeDecodeError as exc:
        log.info("Decoded bytes are not valid UTF-8 text: %s", exc)
        return helpers.build_result(
            tool=TOOL_NAME, status="error",
            error="Decoded data is not valid UTF-8 text.",
        )
    except Exception as exc:  # noqa: BLE001
        log.exception("Unexpected error decoding text")
        return helpers.build_result(
            tool=TOOL_NAME, status="error", error=f"Unexpected error: {exc}",
        )

    return helpers.build_result(
        tool=TOOL_NAME,
        status="success",
        data={"format": fmt, "decoded": decoded},
    )
