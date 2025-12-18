"""
tests/test_encoding.py
-------------------------
Unit tests for security.encoder and security.decoder.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from security import encoder, decoder


def test_encoder_base64_roundtrip():
    enc = encoder.run("hello", "base64")
    assert enc["status"] == "success"
    assert enc["data"]["encoded"] == "aGVsbG8="

    dec = decoder.run(enc["data"]["encoded"], "base64")
    assert dec["status"] == "success"
    assert dec["data"]["decoded"] == "hello"


def test_encoder_hex_roundtrip():
    enc = encoder.run("hi", "hex")
    assert enc["data"]["encoded"] == "6869"

    dec = decoder.run("6869", "hex")
    assert dec["data"]["decoded"] == "hi"


def test_encoder_url_roundtrip():
    enc = encoder.run("a b/c", "url")
    dec = decoder.run(enc["data"]["encoded"], "url")
    assert dec["data"]["decoded"] == "a b/c"


def test_encoder_rejects_unsupported_format():
    result = encoder.run("hi", "rot13")
    assert result["status"] == "error"


def test_decoder_rejects_malformed_base64():
    result = decoder.run("not valid base64!!", "base64")
    assert result["status"] == "error"


def test_decoder_rejects_malformed_hex():
    result = decoder.run("zzzz", "hex")
    assert result["status"] == "error"
