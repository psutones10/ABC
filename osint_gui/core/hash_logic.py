"""
Hash identification and generation core logic (no GUI dependencies).
"""

import binascii
import hashlib
import math
import re


HASH_PATTERNS = [
    ("MD5", r"^[a-fA-F0-9]{32}$", 32),
    ("SHA-1", r"^[a-fA-F0-9]{40}$", 40),
    ("SHA-224", r"^[a-fA-F0-9]{56}$", 56),
    ("SHA-256", r"^[a-fA-F0-9]{64}$", 64),
    ("SHA-384", r"^[a-fA-F0-9]{96}$", 96),
    ("SHA-512", r"^[a-fA-F0-9]{128}$", 128),
    ("SHA3-256", r"^[a-fA-F0-9]{64}$", 64),
    ("SHA3-512", r"^[a-fA-F0-9]{128}$", 128),
    ("NTLM", r"^[a-fA-F0-9]{32}$", 32),
    ("MySQL 4.1+", r"^\*[a-fA-F0-9]{40}$", 41),
    ("CRC32", r"^[a-fA-F0-9]{8}$", 8),
    ("bcrypt", r"^\$2[aby]?\$\d{2}\$.{53}$", None),
    ("Argon2", r"^\$argon2(i|d|id)\$", None),
    ("scrypt", r"^\$s0\$", None),
]


def identify_hash(hash_str):
    """Identify possible hash types from the string."""
    hash_str = hash_str.strip()
    matches = []

    for name, pattern, _expected_len in HASH_PATTERNS:
        if re.match(pattern, hash_str):
            matches.append(name)

    if hash_str.startswith("$2"):
        return ["bcrypt"]
    if hash_str.startswith("$argon2"):
        return ["Argon2"]

    return matches if matches else ["Unknown"]


def generate_hashes(text):
    """Generate multiple hash types for given text."""
    text_bytes = text.encode("utf-8")

    hashes = {}
    hash_funcs = {
        "MD5": hashlib.md5,
        "SHA-1": hashlib.sha1,
        "SHA-224": hashlib.sha224,
        "SHA-256": hashlib.sha256,
        "SHA-384": hashlib.sha384,
        "SHA-512": hashlib.sha512,
    }

    for name, func in hash_funcs.items():
        hashes[name] = func(text_bytes).hexdigest()

    try:
        hashes["SHA3-256"] = hashlib.sha3_256(text_bytes).hexdigest()
        hashes["SHA3-512"] = hashlib.sha3_512(text_bytes).hexdigest()
    except AttributeError:
        pass

    try:
        hashes["BLAKE2b"] = hashlib.blake2b(text_bytes).hexdigest()
        hashes["BLAKE2s"] = hashlib.blake2s(text_bytes).hexdigest()
    except AttributeError:
        pass

    hashes["CRC32"] = format(binascii.crc32(text_bytes) & 0xFFFFFFFF, "08x")

    return hashes


def analyze_hash(hash_str):
    """Provide analysis of a hash string."""
    analysis = {
        "hash": hash_str,
        "length": len(hash_str),
        "charset": "",
        "possible_types": identify_hash(hash_str),
    }

    if all(c in "0123456789abcdef" for c in hash_str.lower()):
        analysis["charset"] = "hexadecimal (lowercase)"
    elif all(c in "0123456789abcdefABCDEF" for c in hash_str):
        analysis["charset"] = "hexadecimal (mixed case)"
    elif all(
        c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/="
        for c in hash_str
    ):
        analysis["charset"] = "Base64"
    else:
        analysis["charset"] = "mixed/special characters"

    if hash_str:
        freq = {}
        for c in hash_str:
            freq[c] = freq.get(c, 0) + 1
        entropy = -sum(
            (count / len(hash_str)) * math.log2(count / len(hash_str))
            for count in freq.values()
        )
        analysis["entropy"] = round(entropy, 4)

    return analysis
