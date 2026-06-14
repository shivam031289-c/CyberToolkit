# CyberToolkit

A modular, Python-based CLI toolkit for common network and cybersecurity
utility tasks — ping, DNS/WHOIS lookups, port scanning, HTTP header and
TLS certificate inspection, hashing, encoding, password strength
checking, log analysis, and more.

Developed by: **Shivam**

## Responsible Use
Only run network/security tools (especially the port scanner) against
systems you own or are explicitly authorized to test. The password
checker evaluates a password's strength only - it never cracks or
guesses anyone else's password. `encoder.py`/`decoder.py` perform
representation conversion, NOT encryption.

## Run
    ./shivam            # Linux / macOS
    shivam.bat           # Windows

## Features
| Category | Tools |
|---|---|
| Network | Ping, Traceroute, DNS Lookup, WHOIS Lookup, Port Scanner, HTTP Headers, SSL/TLS Checker, Local Networking Info |
| Security | Hash Generator, File Hash, Password Strength Checker, Encoder, Decoder |
| Analysis | Log Analyzer, IP Info, Session Result Analyzer |
| Reporting | Human-readable text reports, JSON/CSV/TXT export |

## Project Structure
See `network/`, `security/`, `analysis/`, `utils/`, `reports/`, `tests/`.

## Testing
    python3 -m pytest tests/ -v
