"""
Today I Learned Example: Cross-Site Request Forgery (CSRF) Defenses
Date: 2026-12-30
"""

# Cross-Site Request Forgery (CSRF) Defenses
# CSRF attacks trick authenticated users into submitting malicious requests.
# Defense: Generate and validate unpredictable tokens tied to user sessions.

import hmac
import hashlib
import secrets
import time
from urllib.parse import parse_qs

# --- CSRF Token Generation ---
# Best Practice: Use a cryptographically secure random secret per application.
# In production, store SECRET_KEY in environment variables, never in source code.
SECRET_KEY = secrets.token_hex(32)

def generate_csrf_token(session_id: str) -> str:
    """
    Generate a CSRF token bound to a specific session.
    Pattern: HMAC(secret_key, session_id + timestamp)
    This ensures the token is:
      - Unpredictable (tied to secret key)
      - Session-specific (tied to session_id)
      - Time-limited (includes a timestamp component)
    """
    # Use a time window (e.g., 1-hour buckets) to allow token rotation
    # without invalidating tokens mid-session on every page load.
    time_bucket = str(int(time.time()) // 3600)  # Changes every hour
    message = f"{session_id}:{time_bucket}".encode()
    token = hmac.new(SECRET_KEY.encode(), message, hashlib.sha256).hexdigest()
    return token

def validate_csrf_token(session_id: str, submitted_token: str) -> bool:
    """
    Validate a submitted CSRF token against the expected value.
    Best Practice: Use hmac.compare_digest() to prevent timing attacks.
    Accept current AND previous time window to avoid edge-case rejections
    (e.g., token generated just before the hour rolls over).
    """
    if not submitted_token:
        return False

    for time_offset in [0, 1]:  # Check current and previous time window
        time_bucket = str(int(time.time()) // 3600 - time_offset)
        message = f"{session_id}:{time_bucket}".encode()
        expected = hmac.new(SECRET_KEY.encode(), message, hashlib.sha256).hexdigest()
        # compare_digest prevents timing-based token guessing attacks
        if hmac.compare_digest(expected, submitted_token):
            return True
    return False

# --- Simulated Server-Side Request Handling ---

def simulate_form_page(session_id: str) -> dict:
    """Simulate serving an HTML form with an embedded CSRF token."""
    token = generate_csrf_token(session_id)
    print(f"[SERVER] Serving form with CSRF token: {token[:16]}... (truncated)")
    # In real HTML: <input type="hidden" name="csrf_token" value="{token}">
    return {"csrf_token": token, "action": "transfer", "amount": ""}

def handle_post_request(session_id: str, raw_post_body: str) -> str:
    """
    Simulate processing a POST request.
    Defense layers demonstrated here:
      1. CSRF token validation (primary defense)
      2. Session binding (token is useless without matching session)
    """
    params = parse_qs(raw_post_body)
    submitted_token = params.get("csrf_token", [""])[0]
    amount = params.get("amount", ["0"])[0]

    if not validate_csrf_token(session_id, submitted_token):
        # Reject the request — attacker cannot forge a valid token
        return "403 FORBIDDEN: Invalid or missing CSRF token. Request rejected."

    return f"200 OK: Transfer of ${amount} processed successfully."

# --- Demonstration ---

print("=" * 60)
print("CSRF Defense Demonstration")
print("=" * 60)

USER_SESSION = "user-session-abc123"

# Step 1: Legitimate user loads the form and gets a CSRF token
form_data = simulate_form_page(USER_SESSION)
legit_token = form_data["csrf_token"]

# Step 2: Legitimate user submits the form WITH the CSRF token
print("\n[SCENARIO 1] Legitimate form submission:")
legit_body = f"amount=500&csrf_token={legit_token}"
result = handle_post_request(USER_SESSION, legit_body)
print(f"[SERVER] Response: {result}")

# Step 3: Attacker forges a request WITHOUT a valid CSRF token
print("\n[SCENARIO 2] Attacker forged request (no token):")
attack_body = "amount=9999"
result = handle_post_request(USER_SESSION, attack_body)
print(f"[SERVER] Response: {result}")

# Step 4: Attacker uses a fake/random CSRF token
print("\n[SCENARIO 3] Attacker with fake CSRF token:")
fake_body = f"amount=9999
