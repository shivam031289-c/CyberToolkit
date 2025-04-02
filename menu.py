"""
menu.py
-------
Navigation and presentation layer.
Now using the utils layer for consistent display.
No tools wired yet.
"""

from utils import formatter, helpers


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

        if choice == "0":
            print("\nGoodbye!")
            return
        elif choice in ("1", "2", "3"):
            print(formatter.format_error("This section is not implemented yet."))
        else:
            print(formatter.format_error("Invalid option."))
