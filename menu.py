"""
menu.py
-------
Navigation and presentation layer (early scaffold).
No tools wired yet - proves out the main menu loop only.
"""


def main_menu():
    while True:
        print("\n=== MAIN MENU ===")
        print("1. Network Tools (coming soon)")
        print("2. Security Tools (coming soon)")
        print("3. Analysis Tools (coming soon)")
        print("0. Exit")

        choice = input("Select an option: ").strip()

        if choice == "0":
            print("Goodbye!")
            return
        elif choice in ("1", "2", "3"):
            print("This section is not implemented yet.")
        else:
            print("Invalid option.")
