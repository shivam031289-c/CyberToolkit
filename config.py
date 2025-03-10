"""
config.py
---------
Central, application-wide configuration for CyberToolkit.

Nothing sensitive (API keys, passwords, tokens) should ever be hard-coded
here. If secrets are needed in the future, load them from environment
variables or a local, git-ignored .env file.
"""

import os

# ---------------------------------------------------------------------------
# Application metadata
# ---------------------------------------------------------------------------
APP_NAME = "CyberToolkit"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Shivam"

# ---------------------------------------------------------------------------
# Directory paths
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

LOGS_DIR = os.path.join(BASE_DIR, "logs")
EXPORTS_DIR = os.path.join(BASE_DIR, "exports")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
PLUGINS_DIR = os.path.join(BASE_DIR, "plugins")

# Make sure runtime directories exist (safe to call repeatedly)
for _dir in (LOGS_DIR, EXPORTS_DIR):
    os.makedirs(_dir, exist_ok=True)

# ---------------------------------------------------------------------------
# Networking defaults
# ---------------------------------------------------------------------------
DEFAULT_TIMEOUT = 4          # seconds, used by ping/socket/http operations
DEFAULT_PING_COUNT = 4
DEFAULT_TRACEROUTE_MAX_HOPS = 30
DEFAULT_PORT_SCAN_TIMEOUT = 0.6
DEFAULT_PORT_SCAN_RANGE = (1, 1024)   # conservative default range

# ---------------------------------------------------------------------------
# Output / display settings
# ---------------------------------------------------------------------------
SHOW_BANNER_ON_START = True
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# ---------------------------------------------------------------------------
# Logging settings
# ---------------------------------------------------------------------------
LOG_FILE = os.path.join(LOGS_DIR, "cybertoolkit.log")
LOG_LEVEL = "INFO"           # DEBUG / INFO / WARNING / ERROR
LOG_TO_CONSOLE = False       # keep console clean; logs still go to file

# ---------------------------------------------------------------------------
# Export settings
# ---------------------------------------------------------------------------
SUPPORTED_EXPORT_FORMATS = ("json", "csv", "txt")
DEFAULT_EXPORT_FORMAT = "json"
