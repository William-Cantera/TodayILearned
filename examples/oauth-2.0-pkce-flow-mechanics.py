"""
Today I Learned Example: OAuth 2.0 PKCE Flow Mechanics
Date: 2026-12-27
"""

# OAuth 2.0 PKCE (Proof Key for Code Exchange) Flow Mechanics
# PKCE is an extension to the Authorization Code flow that prevents
# authorization code interception attacks. It's essential for:
# - Public clients (mobile apps, SPAs) that cannot securely store client secrets
# - Any OAuth flow where the redirect URI could be intercepted
# - Best practice even for confidential clients (RFC 7636)

import hashlib
import base64
import secrets
import urllib.parse
import json

# --- STEP 1: Generate Code Verifier ---
# The code verifier is a cryptographically random string (43-128 chars)
# It must use unreserved URI characters: [A-Z] / [a-z] / [0-9] / "-" / "." / "_" / "~"
# BEST PRACTICE: Use at least 32 bytes of entropy (secrets module guarantees this)

def generate_code_verifier(length: int = 64) -> str:
    """Generate a high-entropy random code verifier."""
    # secrets.token_urlsafe returns base64url-encoded random bytes
    # This satisfies the unreserved character requirement automatically
    return secrets.token_urlsafe(length)

# --- STEP 2: Generate Code Challenge ---
# The code challenge is a transformed version of the verifier sent in the auth request
# Two methods exist:
#   - S256 (REQUIRED to support, RECOMMENDED): SHA-256 hash, then base64url encode
#   - plain (fallback only if S256 not supported): challenge == verifier (avoid this)

def generate_code_challenge(verifier: str) -> str:
    """Derive the S256 code challenge from the verifier."""
    # Encode verifier as ASCII bytes, hash with SHA-256
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    # Base64url encode WITHOUT padding (RFC 4648 §5, padding stripped per RFC 7636)
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    return challenge

# --- STEP 3: Build Authorization URL ---
# The client sends the code_challenge and code_challenge_method to the auth server
# The server stores the challenge, associates it with the issued auth code

def build_authorization_url(
    auth_endpoint: str,
    client_id: str,
    redirect_uri: str,
    scope: str,
    code_challenge: str,
    state: str,
) -> str:
    """Construct the authorization request URL."""
    params = {
        "response_type": "code",          # We want an authorization code
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "scope": scope,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",   # Always prefer S256 over plain
        "state": state,                    # CSRF protection token
    }
    return f"{auth_endpoint}?{urllib.parse.urlencode(params)}"

# --- STEP 4: Simulate Token Exchange Request Body ---
# After the user authenticates and the server redirects back with an auth code,
# the client exchanges the code for tokens by sending the ORIGINAL code_verifier
# The server recomputes the challenge and compares — no secret needed!

def build_token_request(
    client_id: str,
    redirect_uri: str,
    auth_code: str,
    code_verifier: str,
) -> dict:
    """Build the token endpoint POST parameters."""
    return {
        "grant_type": "authorization_code",
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "code": auth_code,
        "code_verifier": code_verifier,    # Proves possession without a secret
    }

# --- DEMO: Walk through the entire PKCE flow ---

if __name__ == "__main__":
    # Simulate client configuration
    CLIENT_ID = "my-public-spa-client"
    REDIRECT_URI = "https://myapp.example.com/callback"
    AUTH_ENDPOINT = "https://auth.example.com/oauth/authorize"
    SCOPE = "openid profile email"

    # 1. Generate PKCE pair (done fresh for every authorization request)
    verifier = generate_code_verifier()
    challenge = generate_code_challenge(verifier)
    state = secrets.token_urlsafe(16)      # Fresh CSRF token per request

    print("=== PKCE Flow Demonstration ===\n")
    print(f"[1] Code Verifier  : {verifier[:40]}... (len={len(verifier)})")
    print(f"[2] Code Challenge : {challenge}")
    print(f"[3] State (CSRF)   : {state}\n")

    # 2. Build and display the authorization URL sent to the browser
    auth
