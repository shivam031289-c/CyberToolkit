"""
security/filehash.py
----------------------
File hash tool: computes cryptographic digests of a file's contents for
integrity verification. Reads the file in chunks so large files do not
need to be loaded fully into memory.
"""

import hashlib
import os

from utils import validators, helpers, logger

log = logger.get_logger("security.filehash")

TOOL_NAME = "filehash"

SUPPORTED_ALGORITHMS = ("md5", "sha1", "sha256", "sha512")
CHUNK_SIZE = 65536  # 64 KB


def run(file_path: str, algorithms=None) -> dict:
    if not validators.is_valid_file_path_string(file_path):
        return helpers.build_result(
            tool=TOOL_NAME, status="error",
            error="Invalid file path.",
        )

    if not os.path.isfile(file_path):
        log.warning("File not found: %s", file_path)
        return helpers.build_result(
            tool=TOOL_NAME, status="error", target=file_path,
            error="File not found.",
        )

    algorithms = algorithms or SUPPORTED_ALGORITHMS
    invalid = [a for a in algorithms if a not in SUPPORTED_ALGORITHMS]
    if invalid:
        return helpers.build_result(
            tool=TOOL_NAME, status="error", target=file_path,
            error=f"Unsupported algorithm(s): {', '.join(invalid)}. "
                  f"Supported: {', '.join(SUPPORTED_ALGORITHMS)}",
        )

    log.info("Hashing file %s with algorithms: %s", file_path, ",".join(algorithms))

    hashers = {algo: hashlib.new(algo) for algo in algorithms}

    try:
        file_size = os.path.getsize(file_path)
        with open(file_path, "rb") as f:
            while True:
                chunk = f.read(CHUNK_SIZE)
                if not chunk:
                    break
                for hasher in hashers.values():
                    hasher.update(chunk)
    except PermissionError:
        log.error("Permission denied reading file %s", file_path)
        return helpers.build_result(
            tool=TOOL_NAME, status="error", target=file_path,
            error="Permission denied while reading file.",
        )
    except Exception as exc:  # noqa: BLE001
        log.exception("Unexpected error hashing file %s", file_path)
        return helpers.build_result(
            tool=TOOL_NAME, status="error", target=file_path,
            error=f"Unexpected error: {exc}",
        )

    digests = {algo: hasher.hexdigest() for algo, hasher in hashers.items()}

    log.info("File hash complete for %s (%d bytes)", file_path, file_size)
    return helpers.build_result(
        tool=TOOL_NAME,
        status="success",
        target=file_path,
        data={
            "file_size_bytes": file_size,
            "digests": digests,
        },
    )
