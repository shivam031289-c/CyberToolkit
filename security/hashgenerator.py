"""
security/hashgenerator.py
---------------------------
Hash generator tool: computes cryptographic digests of arbitrary text
input using the standard library's hashlib.
"""

import hashlib

from utils import validators, helpers, logger

log = logger.get_logger("security.hashgenerator")

TOOL_NAME = "hashgenerator"

SUPPORTED_ALGORITHMS = ("md5", "sha1", "sha256", "sha512")


def run(text: str, algorithms=None) -> dict:
    if not validators.is_non_empty_string(text):
        return helpers.build_result(
            tool=TOOL_NAME, status="error",
            error="Input text cannot be empty.",
        )

    algorithms = algorithms or SUPPORTED_ALGORITHMS
    invalid = [a for a in algorithms if a not in SUPPORTED_ALGORITHMS]
    if invalid:
        return helpers.build_result(
            tool=TOOL_NAME, status="error",
            error=f"Unsupported algorithm(s): {', '.join(invalid)}. "
                  f"Supported: {', '.join(SUPPORTED_ALGORITHMS)}",
        )

    log.info("Generating hashes (%s) for provided text (len=%d)",
              ",".join(algorithms), len(text))

    encoded = text.encode("utf-8")
    digests = {}
    for algo in algorithms:
        hasher = hashlib.new(algo)
        hasher.update(encoded)
        digests[algo] = hasher.hexdigest()

    return helpers.build_result(
        tool=TOOL_NAME,
        status="success",
        data={
            "input_length": len(text),
            "digests": digests,
        },
    )
