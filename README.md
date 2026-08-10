# CyberToolkit

A modular, Python-based CLI toolkit for common network and cybersecurity
utility tasks — ping, DNS/WHOIS lookups, port scanning, HTTP header and
TLS certificate inspection, hashing, encoding, password strength
checking, log analysis, and more.

Developed by: **Shivam**

## Installation & Running

### 💻 On Windows / macOS / Linux (Laptop or Desktop)

**1. Install Python 3.8+** (skip if already installed)
- Windows: download from [python.org](https://www.python.org/downloads/) → during install, check **"Add Python to PATH"**
- macOS: `brew install python3` (or download from python.org)
- Linux: `sudo apt install python3` (Debian/Ubuntu) or your distro's package manager

**2. Get the code**
```bash
git clone https://github.com/shivam031289-c/CyberToolkit.git
cd CyberToolkit
```
(No `git`? Just download the ZIP from the green **Code** button above → **Download ZIP** → extract it → open a terminal inside that folder.)

**3. Run the app**
```bash
python3 main.py
```
or use the custom launcher:
```bash
./shivam           # Linux / macOS
shivam.bat          # Windows
```

No extra packages need to be installed — CyberToolkit only uses Python's standard library.

---

### 📱 On Android (via Termux)

**1. Install Termux**
- Recommended: install from [F-Droid](https://f-droid.org/packages/com.termux/) (the Play Store version is outdated)

**2. Set up Termux** (run each line one at a time)
```bash
termux-setup-storage
pkg update -y
pkg install python git -y
```

**3. Get the code**
```bash
git clone https://github.com/shivam031289-c/CyberToolkit.git
cd CyberToolkit
```

**4. Run the app**
```bash
python main.py
```
or:
```bash
python shivam
```
(On Termux, `./shivam` may not run directly since the executable bit and Python path can behave differently — running it with `python shivam` always works.)

---

## Responsible Use
Only run network/security tools (especially the port scanner) against
systems you own or are explicitly authorized to test. The password
checker evaluates a password's strength only - it never cracks or
guesses anyone else's password. `encoder.py`/`decoder.py` perform
representation conversion, NOT encryption.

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
