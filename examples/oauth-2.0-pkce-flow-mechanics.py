"""
Today I Learned Example: OAuth 2.0 PKCE Flow Mechanics
Date: 2026-12-04
"""

# OAuth 2.0 PKCE (Proof Key for Code Exchange) Flow Mechanics
# ================================================================
# PKCE (RFC 7636) is an extension to the Authorization Code flow that prevents
# authorization code interception attacks. It's essential for:
# - Mobile/native apps that can't securely store client secrets
# - Single-page applications (SPAs)
# - Any public client where the client secret would be exposed
#
# HOW IT WORKS:
# 1. Client generates a random "code_verifier"
# 2. Client creates a "code_challenge" by hashing the verifier (SHA-256)
# 3. Client sends code_challenge with the authorization request
# 4. Auth server stores the challenge, returns authorization code
# 5. Client sends code_verifier when exchanging code for tokens
# 6. Auth server verifies: SHA256(verifier) == stored challenge
# This proves the token requester is the same entity that started the flow

import os
import hashlib
import base64
import urllib.parse
import secrets

# ── Step 1: Generate the Code Verifier ───────────────────────────────────────
# The code_verifier is a high-entropy cryptographic random string.
# RFC 7636 requires: 43-128 characters, URL-safe chars [A-Z a-z 0-9 - . _ ~]
# BEST PRACTICE: Use at least 32 random bytes (gives 43+ base64url chars)

def generate_code_verifier(length_bytes: int = 32) -> str:
    """Generate a cryptographically secure random code verifier."""
    # secrets.token_bytes is the correct tool — never use random.randbytes here
    random_bytes = secrets.token_bytes(length_bytes)
    # base64url encoding (no padding) produces URL-safe characters
    verifier = base64.urlsafe_b64encode(random_bytes).rstrip(b"=").decode("ascii")
    print(f"[1] Code Verifier  : {verifier}")
    print(f"    Length         : {len(verifier)} chars (RFC min=43, max=128)")
    return verifier

# ── Step 2: Derive the Code Challenge ────────────────────────────────────────
# The challenge is sent to the auth server BEFORE the flow begins.
# S256 method: code_challenge = BASE64URL(SHA256(ASCII(code_verifier)))
# BEST PRACTICE: Always use S256 — "plain" method offers no real protection

def generate_code_challenge(verifier: str) -> str:
    """Derive the PKCE code challenge from the verifier using SHA-256."""
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    print(f"[2] Code Challenge : {challenge}")
    print(f"    Method         : S256 (SHA-256 hash of verifier)")
    return challenge

# ── Step 3: Build the Authorization URL ──────────────────────────────────────
# This URL is opened in the user's browser. The auth server stores the
# code_challenge tied to the session so it can verify later.

def build_authorization_url(
    auth_endpoint: str,
    client_id: str,
    redirect_uri: str,
    scope: str,
    code_challenge: str,
) -> tuple[str, str]:
    """Construct the authorization URL with PKCE parameters."""
    state = secrets.token_urlsafe(16)   # CSRF protection — always include state
    params = {
        "response_type": "code",
        "client_id":     client_id,
        "redirect_uri":  redirect_uri,
        "scope":         scope,
        "state":         state,
        "code_challenge":        code_challenge,
        "code_challenge_method": "S256",
    }
    url = f"{auth_endpoint}?{urllib.parse.urlencode(params)}"
    print(f"[3] Authorization URL (open in browser):\n    {url}")
    print(f"    State (store for CSRF check): {state}")
    return url, state

# ── Step 4: Simulate Token Exchange ──────────────────────────────────────────
# After the user authenticates, the server returns an authorization code.
# The client exchanges it for tokens by sending the ORIGINAL code_verifier.
# The server recomputes SHA256(verifier) and compares to stored challenge.

def build_token_request_body(
    code: str, verifier: str, client_id: str, redirect_uri: str
) -> dict:
    """Build the POST body for the token endpoint (code + verifier)."""
    body = {
        "grant_type":    "authorization_code",
        "code":          code,
        "redirect_uri":  redirect_uri,
