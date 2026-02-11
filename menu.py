"""
menu.py
-------
Navigation and presentation layer. Handles the main menu, category
menus, and user input collection for each tool. Tool implementation
details do NOT live here - this module only calls into tool modules
and displays whatever structured result they return.
"""

from utils import helpers, formatter, logger
from network import (
    ping, traceroute, dnslookup, whoislookup,
    portscanner, headers, sslchecker, networkinginfo,
)
from security import hashgenerator, filehash, passwordchecker, encoder, decoder
from analysis import loganalyzer, ipinfo, result_analyzer
from reports import report_generator, exporter

log = logger.get_logger("menu")

# Session history of results, used for reporting/exporting/analysis
_session_results = []


# ---------------------------------------------------------------------------
# Shared display / post-result actions
# ---------------------------------------------------------------------------
def _handle_result(result: dict):
    print(formatter.format_result(result))
    _session_results.append(result)

    if result.get("status") == "success":
        if helpers.confirm("Save this result to a report?"):
            path = report_generator.generate_report(result)
            print(f"  -> Report saved: {path}")

        if helpers.confirm("Export this result to a file?"):
            fmt = helpers.safe_input(
                "  Format (json/csv/txt) [json]: "
            ).lower() or "json"
            try:
                path = exporter.export(result, fmt)
                print(f"  -> Exported: {path}")
            except ValueError as exc:
                print(formatter.format_error(str(exc)))


def _pause():
    input("\nPress Enter to return to the menu...")


# ---------------------------------------------------------------------------
# Network menu
# ---------------------------------------------------------------------------
def _network_menu():
    options = [
        ("1", "Ping"),
        ("2", "Traceroute"),
        ("3", "DNS Lookup"),
        ("4", "WHOIS Lookup"),
        ("5", "Port Scanner"),
        ("6", "HTTP Headers"),
        ("7", "SSL Checker"),
        ("8", "Local Networking Info"),
        ("0", "Back to Main Menu"),
    ]

    while True:
        print(formatter.format_menu("NETWORK TOOLS", options))
        choice = helpers.safe_input("Select an option: ")

        if choice == "1":
            target = helpers.safe_input("Target host/IP: ")
            _handle_result(ping.run(target))
            _pause()
        elif choice == "2":
            target = helpers.safe_input("Target host/IP: ")
            _handle_result(traceroute.run(target))
            _pause()
        elif choice == "3":
            target = helpers.safe_input("Hostname to resolve: ")
            _handle_result(dnslookup.run(target))
            _pause()
        elif choice == "4":
            target = helpers.safe_input("Domain (e.g. example.com): ")
            _handle_result(whoislookup.run(target))
            _pause()
        elif choice == "5":
            target = helpers.safe_input("Target host/IP: ")
            start = helpers.safe_input("Start port [1]: ") or "1"
            end = helpers.safe_input("End port [1024]: ") or "1024"
            print("[!] Only scan systems you own or are authorized to test.")
            try:
                _handle_result(portscanner.run(target, int(start), int(end)))
            except ValueError:
                print(formatter.format_error("Ports must be numeric."))
            _pause()
        elif choice == "6":
            url = helpers.safe_input("URL: ")
            _handle_result(headers.run(url))
            _pause()
        elif choice == "7":
            host = helpers.safe_input("Host (e.g. example.com): ")
            _handle_result(sslchecker.run(host))
            _pause()
        elif choice == "8":
            _handle_result(networkinginfo.run())
            _pause()
        elif choice == "0":
            return
        else:
            print(formatter.format_error("Invalid option."))


# ---------------------------------------------------------------------------
# Security menu
# ---------------------------------------------------------------------------
def _security_menu():
    options = [
        ("1", "Hash Generator (text)"),
        ("2", "File Hash"),
        ("3", "Password Strength Checker"),
        ("4", "Encoder"),
        ("5", "Decoder"),
        ("0", "Back to Main Menu"),
    ]

    while True:
        print(formatter.format_menu("SECURITY TOOLS", options))
        choice = helpers.safe_input("Select an option: ")

        if choice == "1":
            text = helpers.safe_input("Text to hash: ")
            _handle_result(hashgenerator.run(text))
            _pause()
        elif choice == "2":
            path = helpers.safe_input("File path: ")
            _handle_result(filehash.run(path))
            _pause()
        elif choice == "3":
            import getpass
            try:
                pw = getpass.getpass("Password to evaluate (hidden input): ")
            except Exception:
                pw = helpers.safe_input("Password to evaluate: ")
            _handle_result(passwordchecker.run(pw))
            _pause()
        elif choice == "4":
            text = helpers.safe_input("Text to encode: ")
            fmt = helpers.safe_input("Format (base64/hex/url): ")
            _handle_result(encoder.run(text, fmt))
            _pause()
        elif choice == "5":
            text = helpers.safe_input("Text to decode: ")
            fmt = helpers.safe_input("Format (base64/hex/url): ")
            _handle_result(decoder.run(text, fmt))
            _pause()
        elif choice == "0":
            return
        else:
            print(formatter.format_error("Invalid option."))


# ---------------------------------------------------------------------------
# Analysis menu
# ---------------------------------------------------------------------------
def _analysis_menu():
    options = [
        ("1", "Log Analyzer"),
        ("2", "IP Info"),
        ("3", "Analyze Session Results"),
        ("0", "Back to Main Menu"),
    ]

    while True:
        print(formatter.format_menu("ANALYSIS TOOLS", options))
        choice = helpers.safe_input("Select an option: ")

        if choice == "1":
            path = helpers.safe_input("Log file path: ")
            _handle_result(loganalyzer.run(path))
            _pause()
        elif choice == "2":
            ip = helpers.safe_input("IP address: ")
            _handle_result(ipinfo.run(ip))
            _pause()
        elif choice == "3":
            if not _session_results:
                print(formatter.format_error("No results in this session yet."))
            else:
                _handle_result(result_analyzer.run(_session_results))
            _pause()
        elif choice == "0":
            return
        else:
            print(formatter.format_error("Invalid option."))


# ---------------------------------------------------------------------------
# Main menu
# ---------------------------------------------------------------------------
def main_menu():
    options = [
        ("1", "Network Tools"),
        ("2", "Security Tools"),
        ("3", "Analysis Tools"),
        ("0", "Exit"),
    ]

    while True:
        print(formatter.format_menu(f"MAIN MENU", options))
        choice = helpers.safe_input("Select an option: ")

        if choice == "1":
            _network_menu()
        elif choice == "2":
            _security_menu()
        elif choice == "3":
            _analysis_menu()
        elif choice == "0":
            log.info("User exited via main menu.")
            print("\nGoodbye!")
            return
        else:
            print(formatter.format_error("Invalid option."))
