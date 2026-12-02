"""
Today I Learned Example: Cross-Site Request Forgery (CSRF) Defenses
Date: 2026-12-01
"""

# Cross-Site Request Forgery (CSRF) Defenses
# CSRF attacks trick authenticated users into unknowingly submitting malicious requests.
# This script demonstrates core CSRF defense techniques using only the Python standard library.

import hmac
import hashlib
import secrets
import time
from urllib.parse import urlencode, parse_qs

# ─── CONFIGURATION ────────────────────────────────────────────────────────────
# SECRET_KEY: a long, random server-side secret never exposed to clients.
# In production, load this from an environment variable or secrets manager.
SECRET_KEY = secrets.token_bytes(32)

TOKEN_EXPIRY_SECONDS = 3600  # Tokens older than 1 hour are rejected.


# ─── TOKEN GENERATION ─────────────────────────────────────────────────────────
def generate_csrf_token(session_id: str) -> str:
    """
    Generate a signed CSRF token tied to a specific user session.

    Pattern: Synchronizer Token Pattern
    - A unique, unpredictable token is embedded in every state-changing form.
    - The server validates the token on POST/PUT/DELETE requests.
    - Binding the token to session_id prevents token reuse across sessions.
    """
    timestamp = str(int(time.time()))
    random_nonce = secrets.token_hex(16)          # Extra entropy per request
    raw = f"{session_id}:{timestamp}:{random_nonce}"

    # HMAC-SHA256 signs the payload so the server can verify authenticity
    # without storing every issued token (stateless verification).
    signature = hmac.new(SECRET_KEY, raw.encode(), hashlib.sha256).hexdigest()
    token = f"{raw}:{signature}"
    return token


# ─── TOKEN VALIDATION ─────────────────────────────────────────────────────────
def validate_csrf_token(token: str, session_id: str) -> bool:
    """
    Validate a CSRF token submitted with a state-changing request.

    Best practices enforced here:
    1. Constant-time comparison (hmac.compare_digest) prevents timing attacks.
    2. Expiry check limits the window of token reuse.
    3. Session binding ensures a token from user A cannot be used by user B.
    """
    try:
        parts = token.split(":")
        if len(parts) != 4:
            return False

        token_session, timestamp_str, nonce, provided_sig = parts

        # 1. Session binding check
        if token_session != session_id:
            print("  [REJECT] Token session mismatch.")
            return False

        # 2. Expiry check
        age = int(time.time()) - int(timestamp_str)
        if age > TOKEN_EXPIRY_SECONDS:
            print("  [REJECT] Token expired.")
            return False

        # 3. Recompute expected signature and compare in constant time
        raw = f"{token_session}:{timestamp_str}:{nonce}"
        expected_sig = hmac.new(SECRET_KEY, raw.encode(), hashlib.sha256).hexdigest()

        if not hmac.compare_digest(expected_sig, provided_sig):
            print("  [REJECT] Signature mismatch — possible forgery!")
            return False

        return True

    except (ValueError, OverflowError):
        return False


# ─── SIMULATION ───────────────────────────────────────────────────────────────
def simulate_form_submission(session_id: str, token: str, payload: dict) -> None:
    """Simulate a server receiving a POST form submission."""
    print(f"\n  Payload : {urlencode(payload)}")
    print(f"  Session : {session_id}")
    if validate_csrf_token(token, session_id):
        print("  [ALLOW]  Request is legitimate — processing form.")
    else:
        print("  [BLOCK]  Request rejected as potential CSRF attack.")


# ─── DEMO ─────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 60)
    print("       CSRF Defense Demo — Synchronizer Token Pattern")
    print("=" * 60)

    alice_session = "session-alice-abc123"
    token = generate_csrf_token(alice_session)
    print(f"\n[1] Legitimate request (Alice uses her own token):")
    simulate_form_submission(alice_session, token, {"action": "transfer", "amount": "100"})

    print(f"\n[2] CSRF attack (Mallory forges a request for Alice's session):")
    forged_token = generate_csrf_token("session-mallory-xyz")  # Different session
    simulate_form_submission(alice_session, forged_token, {"action": "transfer", "amount": "9
