"""
menu.py
-------
Navigation and presentation layer.

Every successful tool result can now optionally be saved as a
human-readable report and/or exported to JSON/CSV/TXT.
"""

from utils import formatter, helpers
from network import ping
from reports import report_generator, exporter

_session_results = []


def _handle_result(result: dict):
    print(formatter.format_result(result))
    _session_results.append(result)

    if result.get("status") == "success":
        if helpers.confirm("Save this result to a report?"):
            path = report_generator.generate_report(result)
            print(f"  -> Report saved: {path}")

        if helpers.confirm("Export this result to a file?"):
            fmt = helpers.safe_input("  Format (json/csv/txt) [json]: ").lower() or "json"
            try:
                path = exporter.export(result, fmt)
                print(f"  -> Exported: {path}")
            except ValueError as exc:
                print(formatter.format_error(str(exc)))


def _network_menu():
    options = [
        ("1", "Ping"),
        ("0", "Back to Main Menu"),
    ]

    while True:
        print(formatter.format_menu("NETWORK TOOLS", options))
        choice = helpers.safe_input("Select an option: ")

        if choice == "1":
            target = helpers.safe_input("Target host/IP: ")
            _handle_result(ping.run(target))
            input("\nPress Enter to return to the menu...")
        elif choice == "0":
            return
        else:
            print(formatter.format_error("Invalid option."))


def main_menu():
    options = [
        ("1", "Network Tools"),
        ("2", "Security Tools"),
        ("3", "Analysis Tools"),
        ("0", "Exit"),
    ]

    while True:
        print(formatter.format_menu("MAIN MENU", options))
        choice = helpers.safe_input("Select an option: ")

        if choice == "1":
            _network_menu()
        elif choice in ("2", "3"):
            print(formatter.format_error("This section is not implemented yet."))
        elif choice == "0":
            print("\nGoodbye!")
            return
        else:
            print(formatter.format_error("Invalid option."))
