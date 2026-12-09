"""
Today I Learned Example: Reverse Proxy Header Hardening (X-Forwarded-For)
Date: 2026-12-08
"""

# Reverse Proxy Header Hardening (X-Forwarded-For)
#
# WHAT THIS PATTERN DOES:
# When your application sits behind a reverse proxy (nginx, AWS ALB, Cloudflare, etc.),
# the real client IP is passed via the X-Forwarded-For (XFF) header. However, clients
# can FORGE this header, injecting fake IPs to bypass rate limiting, geo-blocking, or
# audit logging. This script demonstrates safe XFF parsing.
#
# WHEN TO USE IT:
# - Rate limiting by IP address
# - Audit logging / security event tracking
# - Geo-blocking or geo-routing
# - Fraud detection systems
#
# BEST PRACTICES:
# - Only trust IPs added by YOUR infrastructure (rightmost entries)
# - Configure exactly how many trusted proxy hops you have
# - Never blindly trust the leftmost IP in X-Forwarded-For
# - Validate every extracted IP against a proper format

import socket
import ipaddress
from http.server import BaseHTTPRequestHandler, HTTPServer

# --- Configuration ---
# Set this to the number of reverse proxies YOUR infrastructure uses.
# Example: 1 for a single nginx in front of your app.
TRUSTED_PROXY_COUNT = 1

def is_valid_ip(ip_str):
    """Validate that a string is a properly formatted IP address."""
    try:
        ipaddress.ip_address(ip_str.strip())
        return True
    except ValueError:
        return False

def get_real_client_ip(xff_header, remote_addr, trusted_proxy_count=TRUSTED_PROXY_COUNT):
    """
    Safely extract the real client IP from X-Forwarded-For.

    XFF format: X-Forwarded-For: client, proxy1, proxy2
    Each proxy APPENDS its view of the connecting IP.
    The rightmost IP is added by the last (most trusted) proxy.

    Strategy: Strip 'trusted_proxy_count' IPs from the RIGHT (added by our proxies),
    then take the next rightmost IP as the real client. This prevents a client from
    spoofing their IP by pre-loading the header with fake values.
    """
    if not xff_header:
        # No XFF header: the direct connection IS the client
        return remote_addr.strip()

    # Split and clean all IPs in the chain
    ip_chain = [ip.strip() for ip in xff_header.split(",")]

    # Validate every entry — reject the entire header if anything looks malformed
    for ip in ip_chain:
        if not is_valid_ip(ip):
            print(f"[WARNING] Malformed IP in XFF header: '{ip}' — falling back to remote_addr")
            return remote_addr.strip()

    # Remove the rightmost N entries (added by our trusted proxies)
    # The entry just before those is the real client IP
    trusted_index = len(ip_chain) - trusted_proxy_count
    if trusted_index <= 0:
        # Not enough entries: the chain is shorter than expected proxy hops
        print("[WARNING] XFF chain shorter than trusted proxy count — using remote_addr")
        return remote_addr.strip()

    real_ip = ip_chain[trusted_index - 1]
    return real_ip

class HardenedHandler(BaseHTTPRequestHandler):
    """Simple HTTP handler demonstrating hardened XFF extraction."""

    def do_GET(self):
        xff = self.headers.get("X-Forwarded-For", "")
        remote_addr = self.client_address[0]

        real_ip = get_real_client_ip(xff, remote_addr)

        print(f"  Remote TCP addr : {remote_addr}")
        print(f"  X-Forwarded-For : '{xff}'")
        print(f"  Resolved real IP: {real_ip}")
        print("-" * 40)

        response = f"Real client IP: {real_ip}\n".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(response)

    def log_message(self, format, *args):
        pass  # Suppress default access log for cleaner demo output

if __name__ == "__main__":
    # --- Demonstrate the logic directly before starting the server ---
    print("=== X-Forwarded-For Hardening Demo ===\n")

    test_cases = [
        # (xff_header,                          remote_addr,    description)
        ("203.0.113.5, 10.0.0.1",              "10.0.0.1",    "Normal: 1 trusted proxy"),
        ("1.2.3.4, 203.0.113.5, 10.0.0.1",    "10.0.0.1",    "Spoofed prefix
