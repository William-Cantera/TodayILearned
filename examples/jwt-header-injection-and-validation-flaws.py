"""
Today I Learned Example: JWT Header Injection and Validation Flaws
Date: 2026-12-02
"""

# JWT Header Injection and Validation Flaws - Educational Demonstration
# This script shows common JWT vulnerabilities and how to defend against them.
#
# JWT (JSON Web Token) consists of three base64url-encoded parts:
#   Header.Payload.Signature
#
# VULNERABILITIES DEMONSTRATED:
#   1. Algorithm confusion (alg:none attack) - accepting unsigned tokens
#   2. Algorithm switching (RS256 -> HS256) - using public key as HMAC secret
#   3. Proper validation defense patterns
#
# WHEN TO USE THIS KNOWLEDGE:
#   - Security audits of authentication systems
#   - Building JWT validators with proper checks
#   - Understanding why libraries must enforce algorithm whitelisting

import json
import hmac
import hashlib
import base64

# --- Utility: Base64url encode/decode (JWT uses URL-safe base64 without padding) ---
def b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b'=').decode()

def b64url_decode(s: str) -> bytes:
    # Restore padding before decoding
    padding = 4 - len(s) % 4
    return base64.urlsafe_b64decode(s + '=' * (padding % 4))

# --- Build a JWT token (simplified, HS256 only) ---
def create_jwt(payload: dict, secret: str, algorithm: str = "HS256") -> str:
    header = {"alg": algorithm, "typ": "JWT"}
    header_enc = b64url_encode(json.dumps(header).encode())
    payload_enc = b64url_encode(json.dumps(payload).encode())
    signing_input = f"{header_enc}.{payload_enc}".encode()

    if algorithm == "HS256":
        sig = hmac.new(secret.encode(), signing_input, hashlib.sha256).digest()
    elif algorithm == "none":
        sig = b""  # VULNERABILITY: unsigned token
    else:
        raise ValueError(f"Unsupported algorithm: {algorithm}")

    return f"{header_enc}.{payload_enc}.{b64url_encode(sig)}"

# --- VULNERABLE validator: trusts the 'alg' field inside the token header ---
def validate_jwt_VULNERABLE(token: str, secret: str) -> dict:
    parts = token.split('.')
    header = json.loads(b64url_decode(parts[0]))
    payload = json.loads(b64url_decode(parts[1]))
    alg = header.get("alg", "none")  # FLAW: attacker controls this value!

    if alg == "none":
        print("  [VULNERABLE] Accepted unsigned token (alg:none attack succeeded!)")
        return payload  # No signature check at all

    signing_input = f"{parts[0]}.{parts[1]}".encode()
    expected_sig = hmac.new(secret.encode(), signing_input, hashlib.sha256).digest()
    if b64url_encode(expected_sig) == parts[2]:
        return payload
    raise ValueError("Invalid signature")

# --- SECURE validator: caller specifies the expected algorithm (whitelist) ---
def validate_jwt_SECURE(token: str, secret: str, expected_alg: str = "HS256") -> dict:
    parts = token.split('.')
    if len(parts) != 3:
        raise ValueError("Malformed token")

    header = json.loads(b64url_decode(parts[0]))
    alg = header.get("alg")

    # BEST PRACTICE: Reject any algorithm not on your explicit whitelist
    if alg != expected_alg:
        raise ValueError(f"Rejected algorithm '{alg}'. Expected '{expected_alg}'.")

    # BEST PRACTICE: Always verify signature with your own chosen algorithm
    signing_input = f"{parts[0]}.{parts[1]}".encode()
    expected_sig = hmac.new(secret.encode(), signing_input, hashlib.sha256).digest()
    provided_sig = b64url_decode(parts[2])

    # BEST PRACTICE: Use hmac.compare_digest to prevent timing attacks
    if not hmac.compare_digest(expected_sig, provided_sig):
        raise ValueError("Signature verification failed")

    return json.loads(b64url_decode(parts[1]))

# --- Demonstration ---
SECRET = "supersecretkey"
payload = {"user": "alice", "role": "user"}

print("=== JWT Header Injection & Validation Flaws Demo ===\n")

# Legitimate token
legit_token = create_jwt(payload, SECRET, "HS256")
print(f"[1] Legitimate HS256 token:\n    {legit_token}")
print(f"    Secure validation: {validate_jwt_SECURE(legit_token, SECRET)}\n")
