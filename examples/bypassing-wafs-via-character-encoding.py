"""
Today I Learned Example: Bypassing WAFs via Character Encoding
Date: 2026-11-29
"""

# Educational Script: Bypassing WAFs via Character Encoding
# =============================================================
# This script demonstrates how Web Application Firewalls (WAFs) can be
# bypassed using various character encoding techniques. This knowledge
# is essential for:
# - Security researchers testing WAF effectiveness
# - Penetration testers validating defensive controls
# - Developers understanding what WAFs may miss
#
# LEGAL DISCLAIMER: Only use these techniques on systems you own or
# have explicit written permission to test. Unauthorized testing is illegal.

import urllib.parse
import html
import codecs
import binascii

# --- Sample "malicious" payload (SQL injection pattern used for demo) ---
# In real WAF testing, you would send these to your own test environment.
PAYLOAD = "' OR 1=1 --"

print("=" * 60)
print("WAF Bypass via Character Encoding - Educational Demo")
print("=" * 60)
print(f"\n[*] Original payload: {PAYLOAD}\n")

# --- Technique 1: URL Encoding ---
# WAFs often inspect raw query strings. URL encoding replaces special
# characters with %XX hex sequences. Some WAFs fail to decode before
# inspecting, allowing encoded payloads to slip through.
# Best practice: WAFs should normalize URLs before pattern matching.
url_encoded = urllib.parse.quote(PAYLOAD)
print(f"[1] URL Encoded:          {url_encoded}")

# --- Technique 2: Double URL Encoding ---
# If a WAF decodes once and checks, double-encoding can bypass it.
# The server decodes twice, restoring the original payload.
# Best practice: WAFs should recursively decode until stable.
double_url_encoded = urllib.parse.quote(url_encoded)
print(f"[2] Double URL Encoded:   {double_url_encoded}")

# --- Technique 3: HTML Entity Encoding ---
# Useful in contexts where input is reflected in HTML.
# Some WAFs check for SQL/XSS keywords but miss HTML-encoded versions
# that browsers or parsers will decode before execution.
html_encoded = html.escape(PAYLOAD)
print(f"[3] HTML Entity Encoded:  {html_encoded}")

# --- Technique 4: Unicode / UTF-8 Overlong Encoding ---
# Some characters have alternative Unicode representations.
# Overlong UTF-8 sequences represent ASCII chars using more bytes than needed.
# Legacy parsers may accept these while WAFs only check standard encodings.
# Best practice: Validate and normalize Unicode before inspection.
unicode_encoded = PAYLOAD.encode("unicode_escape").decode("ascii")
print(f"[4] Unicode Escape:       {unicode_encoded}")

# --- Technique 5: Hex Encoding ---
# Representing the payload as raw hex bytes.
# Useful in binary protocols or when hex-aware parsers are in use.
hex_encoded = binascii.hexlify(PAYLOAD.encode()).decode()
print(f"[5] Hex Encoded:          {hex_encoded}")

# --- Technique 6: Base64 Encoding ---
# Common in APIs and headers. WAFs may not inspect Base64-encoded bodies
# unless specifically configured to decode and inspect them.
import base64
b64_encoded = base64.b64encode(PAYLOAD.encode()).decode()
print(f"[6] Base64 Encoded:       {b64_encoded}")

# --- Technique 7: Mixed Case + URL Encoding (Evasion Combo) ---
# Combining case variation with partial encoding to evade
# signature-based detection that relies on exact string matches.
mixed = "%27%20Or%201%3D1%20--"
print(f"[7] Mixed Case + URL Enc: {mixed}")

# --- Decoding Verification ---
# This section shows that all encoded forms resolve to the original payload,
# proving they would execute identically on a vulnerable backend.
print("\n[*] Decoding verification (all should match original):")
print(f"    URL decoded:      {urllib.parse.unquote(url_encoded)}")
print(f"    Double decoded:   {urllib.parse.unquote(urllib.parse.unquote(double_url_encoded))}")
print(f"    HTML unescaped:   {html.unescape(html_encoded)}")
print(f"    Hex decoded:      {binascii.unhexlify(hex_encoded).decode()}")
print(f"    Base64 decoded:   {base64.b64decode(b64_encoded).decode()}")

# --- Defense Recommendations ---
print("\n[*] Defense Best Practices:")
print("    1. Normalize/decode input BEFORE WAF inspection (recursive decoding)")
print("    2. Use allowlists instead of blocklists for input validation")
print("    3. Combine WAF with parameterized queries / prepared statements")
print("    4. Regularly test WAF rules with encoding variations")
print("    5. Enable WAF logging to detect evasion attempts in the wild")
