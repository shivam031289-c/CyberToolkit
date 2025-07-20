"""
menu.py
-------
Navigation and presentation layer.

Ping is now wired in - the first fully working end-to-end tool.
Security and Analysis menus are still placeholders.
"""

from utils import formatter, helpers
from network import ping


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
            result = ping.run(target)
            print(formatter.format_result(result))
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
