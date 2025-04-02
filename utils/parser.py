"""
utils/parser.py
----------------
Helpers to convert raw command / protocol output into structured data.
Kept separate from the tools themselves so parsing logic can be tested
and reused independently of the operation that produced the raw output.
"""

import re


def parse_ping_output(raw_output: str) -> dict:
    """
    Extract summary statistics from raw ping command output.
    Works reasonably well for both Linux/macOS and Windows ping formats.
    Returns a dict with whatever fields could be parsed; missing fields
    are omitted rather than guessed.
    """
    result = {}

    # Packet loss, e.g. "4 packets transmitted, 4 received, 0% packet loss"
    loss_match = re.search(r"(\d+(?:\.\d+)?)\s*%\s*packet loss", raw_output)
    if loss_match:
        result["packet_loss_percent"] = float(loss_match.group(1))

    # Windows style: "Lost = 0 (0% loss)"
    if "packet_loss_percent" not in result:
        win_loss = re.search(r"\((\d+)%\s*loss\)", raw_output)
        if win_loss:
            result["packet_loss_percent"] = float(win_loss.group(1))

    # RTT summary (Linux/macOS): min/avg/max/mdev = 10.1/12.3/15.0/1.2 ms
    rtt_match = re.search(
        r"= ([\d.]+)/([\d.]+)/([\d.]+)(?:/([\d.]+))? ms", raw_output
    )
    if rtt_match:
        result["rtt_min_ms"] = float(rtt_match.group(1))
        result["rtt_avg_ms"] = float(rtt_match.group(2))
        result["rtt_max_ms"] = float(rtt_match.group(3))

    # Windows style: Minimum = 1ms, Maximum = 4ms, Average = 2ms
    if "rtt_avg_ms" not in result:
        win_rtt = re.search(
            r"Minimum = (\d+)ms, Maximum = (\d+)ms, Average = (\d+)ms", raw_output
        )
        if win_rtt:
            result["rtt_min_ms"] = float(win_rtt.group(1))
            result["rtt_max_ms"] = float(win_rtt.group(2))
            result["rtt_avg_ms"] = float(win_rtt.group(3))

    return result


def parse_http_headers(raw_headers) -> dict:
    """
    Normalize an HTTP headers object (e.g. from http.client / requests)
    into a plain dict with lower-cased keys for consistent access.
    """
    if raw_headers is None:
        return {}
    items = raw_headers.items() if hasattr(raw_headers, "items") else raw_headers
    return {str(k).strip(): str(v).strip() for k, v in items}


def parse_whois_text(raw_text: str) -> dict:
    """
    Extract a handful of commonly useful fields from raw WHOIS text.
    WHOIS formats vary widely by registry, so this is intentionally
    best-effort and only fills in fields it can confidently find.
    """
    fields = {
        "domain_name": r"Domain Name:\s*(.+)",
        "registrar": r"Registrar:\s*(.+)",
        "creation_date": r"Creation Date:\s*(.+)",
        "expiration_date": r"Registry Expiry Date:\s*(.+)",
        "updated_date": r"Updated Date:\s*(.+)",
        "name_servers": r"Name Server:\s*(.+)",
    }

    result = {}
    for key, pattern in fields.items():
        matches = re.findall(pattern, raw_text, re.IGNORECASE)
        if not matches:
            continue
        cleaned = [m.strip() for m in matches]
        result[key] = cleaned if key == "name_servers" else cleaned[0]

    return result


def split_lines(raw_output: str) -> list:
    """Split raw multi-line command output into a clean list of lines."""
    if not raw_output:
        return []
    return [line.strip() for line in raw_output.splitlines() if line.strip()]
