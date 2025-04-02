#!/usr/bin/env python3
"""
main.py
-------
Application entry point for CyberToolkit.

Responsibilities:
    - Initialize configuration and logging
    - Show the startup banner
    - Hand off control to the menu/presentation layer
    - Exit cleanly, including on Ctrl+C

This file intentionally contains NO tool logic - see network/, security/,
and analysis/ for individual tool implementations, and menu.py for
navigation.
"""

import sys

import config
from utils import banner, logger
import menu


def main():
    log = logger.get_logger("main")
    log.info("=" * 40)
    log.info("%s v%s starting up", config.APP_NAME, config.APP_VERSION)

    if config.SHOW_BANNER_ON_START:
        banner.show_banner()

    try:
        menu.main_menu()
    except KeyboardInterrupt:
        print("\n\n[!] Interrupted by user. Exiting cleanly.")
        log.info("Application interrupted by user (KeyboardInterrupt).")
    except Exception as exc:  # noqa: BLE001 - top-level safety net
        log.exception("Unhandled exception reached main()")
        print(f"\n[!] An unexpected error occurred: {exc}")
        print("    Details have been written to the log file.")
        sys.exit(1)
    finally:
        log.info("%s shutting down", config.APP_NAME)


if __name__ == "__main__":
    main()
