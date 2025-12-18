"""
security/passwordchecker.py
------------------------------
Password strength checker. This module evaluates the STRENGTH of a
password the user provides about themselves - it does not, and will
never, attempt to crack, brute-force, or guess passwords belonging to
someone else.

The raw password is never logged or written to disk; only a redacted
form is used in log messages.
"""

import math
import re

from utils import validators, helpers, logger

log = logger.get_logger("security.passwordchecker")

TOOL_NAME = "passwordchecker"

COMMON_PASSWORDS = {
    "123456", "password", "123456789", "12345678", "12345", "qwerty",
    "abc123", "111111", "123123", "admin", "letmein", "welcome",
    "monkey", "iloveyou", "1234567", "password1", "1234567890",
}


def _charset_size(password: str) -> int:
    size = 0
    if re.search(r"[a-z]", password):
        size += 26
    if re.search(r"[A-Z]", password):
        size += 26
    if re.search(r"\d", password):
        size += 10
    if re.search(r"[^A-Za-z0-9]", password):
        size += 32  # rough estimate for common symbols
    return size or 1


def _estimate_entropy_bits(password: str) -> float:
    charset = _charset_size(password)
    return round(len(password) * math.log2(charset), 1)


def run(password: str) -> dict:
    if not isinstance(password, str) or password == "":
        return helpers.build_result(
            tool=TOOL_NAME, status="error",
            error="Password cannot be empty.",
        )

    redacted = logger.redact(password)
    log.info("Evaluating password strength for input: %s", redacted)

    length = len(password)
    has_lower = bool(re.search(r"[a-z]", password))
    has_upper = bool(re.search(r"[A-Z]", password))
    has_digit = bool(re.search(r"\d", password))
    has_symbol = bool(re.search(r"[^A-Za-z0-9]", password))
    is_common = password.lower() in COMMON_PASSWORDS

    entropy_bits = _estimate_entropy_bits(password)

    checks_passed = sum([
        length >= 8,
        length >= 12,
        has_lower and has_upper,
        has_digit,
        has_symbol,
        not is_common,
    ])

    if is_common or length < 6:
        rating = "very weak"
    elif checks_passed <= 2:
        rating = "weak"
    elif checks_passed <= 4:
        rating = "moderate"
    elif checks_passed == 5:
        rating = "strong"
    else:
        rating = "very strong"

    suggestions = []
    if length < 12:
        suggestions.append("Use at least 12 characters.")
    if not (has_lower and has_upper):
        suggestions.append("Mix uppercase and lowercase letters.")
    if not has_digit:
        suggestions.append("Include at least one digit.")
    if not has_symbol:
        suggestions.append("Include at least one symbol.")
    if is_common:
        suggestions.append("Avoid commonly used/leaked passwords.")

    log.info("Password evaluated: rating=%s, entropy=%.1f bits", rating, entropy_bits)

    return helpers.build_result(
        tool=TOOL_NAME,
        status="success",
        data={
            "length": length,
            "has_lowercase": has_lower,
            "has_uppercase": has_upper,
            "has_digit": has_digit,
            "has_symbol": has_symbol,
            "is_commonly_used": is_common,
            "estimated_entropy_bits": entropy_bits,
            "strength_rating": rating,
            "suggestions": suggestions,
        },
    )
