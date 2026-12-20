# TIL: Reverse Proxy Header Hardening (X-Forwarded-For)

*Date: 2026-12-19*

## Summary / Problem Statement

When running applications behind a reverse proxy (Nginx, Cloudflare, AWS ALB), the real client IP is passed via the `X-Forwarded-For` (XFF) header. The problem: **this header can be trivially spoofed by clients**, leading to bypassed rate limits, poisoned audit logs, and broken geo-blocking if your application trusts it blindly.

---

## Key Concepts & Technical Details

**How `X-Forwarded-For` works:**
- Each proxy appends the IP it receives to the header chain
- Format: `X-Forwarded-For: <client>, <proxy1>, <proxy2>`
- The **leftmost** value is the claimed client IP — but it's client-controlled

**The spoofing attack:**
- A malicious client sends: `X-Forwarded-For: 127.0.0.1`
- If your app reads `request.headers['X-Forwarded-For']` directly, it sees `127.0.0.1`
- Result: rate limiting keyed on IP is completely bypassed

**Hardening strategies:**

- **Trust only your known proxy layer** — configure your app to trust a fixed number of proxy hops, not the full header chain
  - Express.js: `app.set('trust proxy', 1)` trusts exactly one upstream proxy
  - Django: use `SECURE_PROXY_SSL_HEADER` and `NUM_PROXIES`
- **Strip and rewrite at the edge** — configure Nginx or your load balancer to *overwrite* (not append) the header before it reaches the app:
  ```nginx
  proxy_set_header X-Forwarded-For $remote_addr;
  ```
- **Use `X-Real-IP` as a controlled alternative** — set it exclusively at the trusted proxy layer so the app never reads raw XFF
- **Allowlist your proxy IPs** — only accept XFF values when the TCP connection originates from a known proxy range

---

## Practical Takeaway / Real-world Gotcha

> **Never read `X-Forwarded-For` directly from raw headers without validating the proxy chain.**

A common gotcha: deploying behind *two* proxies (e.g., Cloudflare → internal ALB → app) and setting `trust proxy = 1` — your app now trusts the ALB-appended IP, not the actual client IP from Cloudflare. Always count your proxy hops explicitly and validate against known infrastructure IPs to avoid silent security regressions during infrastructure changes.
