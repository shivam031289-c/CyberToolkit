"""
network/sslchecker.py
-----------------------
SSL/TLS checker tool: connects to a host over TLS and inspects the
presented certificate (issuer, subject, validity dates, SANs) using the
standard library's ssl module.
"""

import socket
import ssl
import datetime

from utils import validators, helpers, logger
import config

log = logger.get_logger("network.sslchecker")

TOOL_NAME = "sslchecker"

CERT_DATE_FORMAT = "%b %d %H:%M:%S %Y %Z"


def _flatten_name(name_tuples):
    """ssl certs represent subject/issuer as a tuple of tuples of tuples."""
    flat = {}
    for rdn in name_tuples:
        for key, value in rdn:
            flat[key] = value
    return flat


def run(host: str, port: int = 443, timeout: int = None) -> dict:
    host = (host or "").strip()
    timeout = timeout or config.DEFAULT_TIMEOUT

    # Allow the user to paste a URL; extract just the hostname if so
    host = host.replace("https://", "").replace("http://", "").split("/")[0]
    if ":" in host and not validators.is_valid_ip(host):
        host = host.split(":")[0]

    if not validators.is_valid_target(host):
        log.warning("Invalid SSL checker target rejected: %r", host)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=host,
            error="Invalid target. Provide a valid hostname or IP address.",
        )

    if not validators.is_valid_port(port):
        return helpers.build_result(
            tool=TOOL_NAME, status="error", target=host,
            error="Invalid port.",
        )

    log.info("Checking SSL/TLS certificate for %s:%s", host, port)

    context = ssl.create_default_context()

    try:
        with socket.create_connection((host, port), timeout=timeout) as sock:
            with context.wrap_socket(sock, server_hostname=host) as ssock:
                cert = ssock.getpeercert()
                cipher = ssock.cipher()
                tls_version = ssock.version()
    except ssl.SSLCertVerificationError as exc:
        log.info("Certificate verification failed for %s: %s", host, exc)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=host,
            error=f"Certificate verification failed: {exc.verify_message if hasattr(exc, 'verify_message') else exc}",
        )
    except (socket.timeout, socket.gaierror, ConnectionRefusedError, OSError) as exc:
        log.error("Could not establish TLS connection to %s:%s - %s", host, port, exc)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=host,
            error=f"Could not connect: {exc}",
        )
    except Exception as exc:  # noqa: BLE001
        log.exception("Unexpected error checking SSL for %s", host)
        return helpers.build_result(
            tool=TOOL_NAME,
            status="error",
            target=host,
            error=f"Unexpected error: {exc}",
        )

    subject = _flatten_name(cert.get("subject", []))
    issuer = _flatten_name(cert.get("issuer", []))

    not_before = cert.get("notBefore")
    not_after = cert.get("notAfter")

    days_remaining = None
    if not_after:
        try:
            expiry_dt = datetime.datetime.strptime(not_after, CERT_DATE_FORMAT)
            days_remaining = (expiry_dt - datetime.datetime.utcnow()).days
        except ValueError:
            pass

    san_list = [value for key, value in cert.get("subjectAltName", []) if key == "DNS"]

    log.info("SSL check for %s completed (%s days remaining)", host, days_remaining)

    return helpers.build_result(
        tool=TOOL_NAME,
        status="success",
        target=host,
        data={
            "common_name": subject.get("commonName"),
            "issuer": issuer.get("commonName") or issuer.get("organizationName"),
            "valid_from": not_before,
            "valid_until": not_after,
            "days_remaining": days_remaining,
            "subject_alt_names": san_list,
            "tls_version": tls_version,
            "cipher_suite": cipher[0] if cipher else None,
        },
    )
