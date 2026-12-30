"""
Today I Learned Example: Zero Trust Architecture Principles
Date: 2026-12-29
"""

# Zero Trust Architecture Principles - Educational Python Demo
# Zero Trust = "Never Trust, Always Verify"
# Every request must be authenticated, authorized, and validated
# regardless of where it originates (inside or outside the network).
#
# Core principles demonstrated:
# 1. Verify explicitly (always authenticate and authorize)
# 2. Use least privilege access (minimal permissions)
# 3. Assume breach (validate everything, log everything)

import hashlib
import hmac
import time
import uuid
import logging
from functools import wraps

# --- Setup structured audit logging (Assume Breach: log everything) ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
audit_log = logging.getLogger("zero_trust_audit")

# --- Simulated credential store (hashed secrets, never plaintext) ---
# Best Practice: Store only hashed credentials, never raw secrets
SECRET_KEY = b"super-secret-signing-key-change-in-prod"
USERS = {
    "alice": {"role": "admin",    "password_hash": hashlib.sha256(b"alicepass").hexdigest()},
    "bob":   {"role": "readonly", "password_hash": hashlib.sha256(b"bobpass").hexdigest()},
}

# --- Resource permission map (Least Privilege) ---
# Each role only gets the minimum access it needs — nothing more
PERMISSIONS = {
    "admin":    {"read", "write", "delete"},
    "readonly": {"read"},
}

# --- Token store: short-lived tokens (Verify Explicitly) ---
# Tokens expire quickly to limit blast radius if compromised
active_tokens: dict[str, dict] = {}
TOKEN_TTL_SECONDS = 30  # Very short-lived for demo purposes

def issue_token(username: str, password: str) -> str | None:
    """Authenticate user and issue a short-lived signed token."""
    user = USERS.get(username)
    if not user:
        audit_log.warning(f"AUTH_FAIL: Unknown user '{username}'")
        return None
    expected_hash = hashlib.sha256(password.encode()).hexdigest()
    # Use hmac.compare_digest to prevent timing attacks
    if not hmac.compare_digest(user["password_hash"], expected_hash):
        audit_log.warning(f"AUTH_FAIL: Bad password for '{username}'")
        return None
    token = str(uuid.uuid4())
    active_tokens[token] = {
        "username": username,
        "role": user["role"],
        "issued_at": time.time(),
    }
    audit_log.info(f"TOKEN_ISSUED: user='{username}' role='{user['role']}'")
    return token

def verify_token(token: str) -> dict | None:
    """Verify token exists and has not expired (Verify Explicitly)."""
    claims = active_tokens.get(token)
    if not claims:
        audit_log.warning("TOKEN_FAIL: Token not found or already revoked")
        return None
    if time.time() - claims["issued_at"] > TOKEN_TTL_SECONDS:
        del active_tokens[token]  # Revoke expired token immediately
        audit_log.warning(f"TOKEN_EXPIRED: user='{claims['username']}'")
        return None
    return claims

def zero_trust_guard(required_permission: str):
    """Decorator enforcing Zero Trust on every function call.
    No action is taken without fresh token verification + permission check."""
    def decorator(func):
        @wraps(func)
        def wrapper(token: str, *args, **kwargs):
            claims = verify_token(token)
            if not claims:
                return "ACCESS DENIED: Invalid or expired token"
            role = claims["role"]
            if required_permission not in PERMISSIONS.get(role, set()):
                audit_log.warning(
                    f"AUTHZ_FAIL: user='{claims['username']}' role='{role}' "
                    f"tried '{required_permission}'"
                )
                return f"ACCESS DENIED: '{role}' cannot '{required_permission}'"
            audit_log.info(
                f"ACCESS_GRANTED: user='{claims['username']}' action='{required_permission}'"
            )
            return func(token, *args, **kwargs)
        return wrapper
    return decorator

# --- Protected resources using the Zero Trust guard ---
@zero_trust_guard("read")
def read_data(token, resource="database"):
    return f"Data from '{resource}': [record1, record2]"

@zero_trust_guard("write")
def write_data(token, payload="new_record"):
    return f"Written to store: '{payload}'"

@zero_trust_guard("delete")
def delete_data(token, record_id="rec_
