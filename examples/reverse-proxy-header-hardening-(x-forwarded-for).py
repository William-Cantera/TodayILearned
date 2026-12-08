"""
Today I Learned Example: Reverse Proxy Header Hardening (X-Forwarded-For)
Date: 2026-12-07
"""

# Reverse Proxy Header Hardening (X-Forwarded-For)
#
# PATTERN: Safely extract the real client IP from X-Forwarded-For headers
# when running behind a trusted reverse proxy (nginx, AWS ALB, Cloudflare, etc.)
#
# WHY THIS MATTERS:
# X-Forwarded-For (XFF) can be spoofed by clients. If your app blindly trusts
# the first IP in the header, an attacker can fake their IP for rate-limiting
# bypass, geo-restriction bypass, or audit log poisoning.
#
# THE SAFE APPROACH:
# Count backwards from the rightmost IP by the number of trusted proxies.
# The rightmost IPs are added by infrastructure you control and cannot be spoofed.
#
# BEST PRACTICES:
# 1. Know exactly how many proxy hops sit between the internet and your app.
# 2. Validate every IP in the chain — reject malformed headers entirely.
# 3. Never trust leftmost IPs without validation; they are client-supplied.
# 4. Prefer a dedicated header (like CF-Connecting-IP) when your proxy supports it.

import ipaddress
from http.server import BaseHTTPRequestHandler, HTTPServer


# Number of trusted reverse proxies in front of this application.
# Example: 1 for a single nginx instance, 2 for nginx + load balancer.
TRUSTED_PROXY_COUNT = 1


def is_valid_ip(ip_str: str) -> bool:
    """Return True if the string is a valid IPv4 or IPv6 address."""
    try:
        ipaddress.ip_address(ip_str.strip())
        return True
    except ValueError:
        return False


def get_real_client_ip(xff_header: str, remote_addr: str, trusted_proxies: int = 1) -> str:
    """
    Safely extract the real client IP from the X-Forwarded-For header.

    XFF format: "client, proxy1, proxy2"
    The rightmost `trusted_proxies` entries are added by infrastructure.
    The entry just to the left of those is the real client IP.

    Falls back to remote_addr if the header is absent or malformed.
    """
    if not xff_header:
        # No XFF header — direct connection, trust remote_addr directly.
        return remote_addr

    # Split and strip all candidate IPs from the header.
    ips = [ip.strip() for ip in xff_header.split(",")]

    # Reject the entire header if any entry is not a valid IP address.
    # Attackers may inject payloads like "127.0.0.1, evil_payload, 10.0.0.1".
    if not all(is_valid_ip(ip) for ip in ips):
        print(f"[WARNING] Malformed X-Forwarded-For header rejected: '{xff_header}'")
        return remote_addr  # Fall back to the direct connection IP.

    # The real client IP sits at index: len(ips) - trusted_proxies - 1
    # Example with TRUSTED_PROXY_COUNT=1 and XFF="1.2.3.4, 10.0.0.1":
    #   ips = ["1.2.3.4", "10.0.0.1"]  → index = 2 - 1 - 1 = 0 → "1.2.3.4" ✓
    real_ip_index = len(ips) - trusted_proxies - 1

    if real_ip_index < 0:
        # Fewer IPs in the chain than expected — possible misconfiguration.
        print(f"[WARNING] XFF chain shorter than trusted proxy count. Using remote_addr.")
        return remote_addr

    return ips[real_ip_index]


class DemoHandler(BaseHTTPRequestHandler):
    """Minimal HTTP handler that demonstrates XFF hardening."""

    def do_GET(self):
        xff = self.headers.get("X-Forwarded-For", "")
        remote = self.client_address[0]

        real_ip = get_real_client_ip(xff, remote, TRUSTED_PROXY_COUNT)

        response = (
            f"Remote address  : {remote}\n"
            f"X-Forwarded-For : {xff or '(not set)'}\n"
            f"Real client IP  : {real_ip}\n"
        )
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(response.encode())

    def log_message(self, fmt, *args):
        print(f"[REQUEST] {self.address_string()} → {fmt % args}")


if __name__ == "__main__":
    # --- Quick unit tests before starting the server ---
    assert get_real_client_ip
