"""
network/headers.py
--------------------
HTTP headers tool: fetches and inspects the HTTP response headers for a
given URL using only the Python standard library (urllib).
"""

import urllib.request
import urllib.error
import socket

from utils import validators, parser, helpers, logger
import config

log = logger.get_logger("network.headers")

TOOL_NAME = "headers"


def run(url: str, timeout: int = None) -> dict:
    url = (url or "").strip()
    timeout = timeout or config.DEFAULT_TIMEOUT

    if not url:
        return helpers.build_result(
            tool=TOOL_NAME, status="error", target=url,
            error="URL cannot be empty.",
        )

    url = validators.normalize_url(url)

    if not validators.is_valid_url(url):
        log.warning("Invalid URL rejected: %r", url)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=url,
            error="Invalid URL format.",
        )

    log.info("Fetching headers for %s", url)

    request = urllib.request.Request(url, method="HEAD",
                                      headers={"User-Agent": "CyberToolkit/1.0"})

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            headers = parser.parse_http_headers(response.headers)
            status_code = response.status
            final_url = response.geturl()
    except urllib.error.HTTPError as exc:
        # Server responded, but with an error status - still useful info
        headers = parser.parse_http_headers(exc.headers)
        log.info("HTTP error while fetching headers for %s: %s", url, exc.code)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="success",
            target=url,
            data={
                "status_code": exc.code,
                "final_url": url,
                "headers": headers,
            },
        )
    except urllib.error.URLError as exc:
        log.error("Could not connect to %s: %s", url, exc.reason)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=url,
            error=f"Could not connect: {exc.reason}",
        )
    except socket.timeout:
        log.error("Timed out fetching headers for %s", url)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=url,
            error="Request timed out.",
        )
    except Exception as exc:  # noqa: BLE001
        log.exception("Unexpected error fetching headers for %s", url)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=url,
            error=f"Unexpected error: {exc}",
        )

    log.info("Fetched %d headers for %s (status %s)", len(headers), url, status_code)
    return helpers.build_result(
        tool=TOOL_NAME,
        status="success",
        target=url,
        data={
            "status_code": status_code,
            "final_url": final_url,
            "headers": headers,
        },
    )
