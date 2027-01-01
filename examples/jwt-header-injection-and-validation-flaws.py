"""
Today I Learned Example: JWT Header Injection and Validation Flaws
Date: 2026-12-31
"""

# JWT Header Injection and Validation Flaws - Educational Demonstration
# This script shows common JWT vulnerabilities and how to defend against them.
# JWTs (JSON Web Tokens) are widely used for authentication/authorization.
# Flaws in validation logic can allow attackers to forge tokens.

import json
import base64
import hmac
import hashlib

# ─── Helpers ────────────────────────────────────────────────────────────────

def b64url_encode(data: bytes) -> str:
    """Base64url encode without padding (standard JWT encoding)."""
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()

def b64url_decode(s: str) -> bytes:
    """Base64url decode, restoring padding."""
    padding = 4 - len(s) % 4
    return base64.urlsafe_b64decode(s + "=" * (padding % 4))

def build_token(header: dict, payload: dict, secret: str) -> str:
    """Build a properly signed HS256 JWT."""
    h = b64url_encode(json.dumps(header, separators=(",", ":")).encode())
    p = b64url_encode(json.dumps(payload, separators=(",", ":")).encode())
    signing_input = f"{h}.{p}".encode()
    sig = hmac.new(secret.encode(), signing_input, hashlib.sha256).digest()
    return f"{h}.{p}.{b64url_encode(sig)}"

# ─── FLAW 1: Algorithm Confusion ("alg: none") ──────────────────────────────
# Attackers set alg=none to strip the signature entirely.
# A naive validator that trusts the header's alg field will skip verification.

def vulnerable_validate_none(token: str, secret: str) -> dict:
    """VULNERABLE: Trusts the alg claim from the token header."""
    header_b64, payload_b64, sig_b64 = token.split(".")
    header = json.loads(b64url_decode(header_b64))
    payload = json.loads(b64url_decode(payload_b64))
    alg = header.get("alg", "").lower()
    if alg == "none":          # <-- attacker exploits this branch
        return payload         # signature is never checked!
    signing_input = f"{header_b64}.{payload_b64}".encode()
    expected = hmac.new(secret.encode(), signing_input, hashlib.sha256).digest()
    if not hmac.compare_digest(b64url_decode(sig_b64), expected):
        raise ValueError("Invalid signature")
    return payload

def secure_validate(token: str, secret: str) -> dict:
    """SECURE: Always enforces HS256; never trusts the header's alg field."""
    header_b64, payload_b64, sig_b64 = token.split(".")
    header = json.loads(b64url_decode(header_b64))
    # BEST PRACTICE: Reject any token whose header declares a different algorithm.
    if header.get("alg") != "HS256":
        raise ValueError(f"Unsupported algorithm: {header.get('alg')}")
    signing_input = f"{header_b64}.{payload_b64}".encode()
    expected = hmac.new(secret.encode(), signing_input, hashlib.sha256).digest()
    if not hmac.compare_digest(b64url_decode(sig_b64), expected):
        raise ValueError("Invalid signature")
    return json.loads(b64url_decode(payload_b64))

# ─── FLAW 2: Header Injection via "kid" (Key ID) ────────────────────────────
# The "kid" header parameter tells the server which key to use.
# If unsanitised, attackers inject a kid pointing to a predictable value
# (e.g., an empty DB row) so they control the signing key.

def vulnerable_kid_lookup(kid: str) -> str:
    """VULNERABLE: Simulates a key store with a SQL-injectable kid lookup."""
    key_store = {"key1": "supersecret", "key2": "anothersecret"}
    # Imagine: SELECT secret FROM keys WHERE id = '<kid>'
    # Attacker injects: kid = "' OR '1'='1" → returns first row (empty string)
    return key_store.get(kid, "")   # empty string = attacker-controlled key!

def secure_kid_lookup(kid: str) -> str:
    """SECURE: Whitelist-only key IDs; reject anything unknown."""
    allowed = {"key1": "supersecret", "key2": "anothersecret"}
    if kid not in allowed:
        raise ValueError(f"Unknown key id: {kid!r}")
    return allowed[
