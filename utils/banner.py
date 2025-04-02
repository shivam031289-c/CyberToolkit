"""
utils/banner.py
----------------
Startup / application presentation banner.
"""

import config


# Simple, portable ASCII banner (avoids relying on non-standard glyphs)
SIMPLE_BANNER = r"""
 ____      _              _____           _ _    _ _
/ ___|   _| |__   ___ _ ___   _|__   ___ | | | _(_) |_
| |  | | | | '_ \ / _ \ '__|| |/ _ \ / _ \| | |/ / | __|
| |__| |_| | |_) |  __/ |   | | (_) | (_) | |   <| | |_
\____\__, |_.__/ \___|_|   |_|\___/ \___/|_|_|\_\_|\__|
     |___/
"""


def show_banner():
    """Print the application banner and basic metadata."""
    print(SIMPLE_BANNER)
    print(f"  {config.APP_NAME} v{config.APP_VERSION}")
    print("  Modular Python CLI Cybersecurity & Network Utility Toolkit")
    print(f"  Developed by: {config.APP_AUTHOR}")
    print("  Use only on systems you own or are explicitly authorized to test.")
    print("-" * 60)
