"""
network/whoislookup.py
------------------------
WHOIS lookup tool: queries the appropriate WHOIS server directly over a
raw TCP socket (port 43) and parses the response. No third-party
dependency required.

Note: WHOIS response formats vary significantly by TLD/registry, so
parsing is best-effort. The full raw response is always included in the
result so nothing is lost even when structured parsing is incomplete.
"""

import socket

from utils import validators, parser, helpers, logger

log = logger.get_logger("network.whoislookup")

TOOL_NAME = "whoislookup"

IANA_WHOIS_SERVER = "whois.iana.org"
WHOIS_PORT = 43
SOCKET_TIMEOUT = 6


def _query_whois_server(server: str, query: str) -> str:
    with socket.create_connection((server, WHOIS_PORT), timeout=SOCKET_TIMEOUT) as sock:
        sock.sendall((query + "\r\n").encode("utf-8", errors="ignore"))
        response_chunks = []
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            response_chunks.append(chunk)
    return b"".join(response_chunks).decode("utf-8", errors="ignore")


def _find_referred_server(iana_response: str):
    for line in iana_response.splitlines():
        if line.lower().startswith("refer:"):
            return line.split(":", 1)[1].strip()
    return None


def run(domain: str) -> dict:
    domain = (domain or "").strip()

    if not validators.is_valid_hostname(domain):
        log.warning("Invalid WHOIS target rejected: %r", domain)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=domain,
            error="Invalid domain. Provide a valid domain name (e.g. example.com).",
        )

    log.info("Running WHOIS lookup for %s", domain)

    try:
        # Step 1: ask IANA which registry-specific WHOIS server to use
        iana_response = _query_whois_server(IANA_WHOIS_SERVER, domain)
        referred_server = _find_referred_server(iana_response)

        raw_response = iana_response
        if referred_server:
            registry_response = _query_whois_server(referred_server, domain)
            raw_response += "\n" + registry_response

    except socket.timeout:
        log.error("WHOIS lookup timed out for %s", domain)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=domain,
            error="WHOIS query timed out.",
        )
    except (socket.gaierror, ConnectionRefusedError, OSError) as exc:
        log.error("WHOIS lookup failed for %s: %s", domain, exc)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=domain,
            error=f"Could not reach WHOIS server: {exc}",
        )
    except Exception as exc:  # noqa: BLE001
        log.exception("Unexpected error during WHOIS lookup for %s", domain)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=domain,
            error=f"Unexpected error: {exc}",
        )

    structured = parser.parse_whois_text(raw_response)
    structured["raw_response"] = raw_response.strip()

    log.info("WHOIS lookup for %s completed", domain)
    return helpers.build_result(
        tool=TOOL_NAME,
        status="success",
        target=domain,
        data=structured,
    )
