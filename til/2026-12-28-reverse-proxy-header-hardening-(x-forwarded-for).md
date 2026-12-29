# TIL: Reverse Proxy Header Hardening (X-Forwarded-For)

*Date: 2026-12-28*

## Summary / Problem Statement

When running applications behind a reverse proxy (Nginx, HAProxy, AWS ALB, etc.), the real client IP is typically passed via the `X-Forwarded-For` (XFF) header. The gotcha: **this header is trivially spoofable by clients** if your application blindly trusts it, leading to broken rate limiting, audit logs, and IP-based access controls.

---

## Key Concepts & Technical Details

**How `X-Forwarded-For` works:**
- Each proxy *appends* the IP it receives to the header chain
- Format: `X-Forwarded-For: client, proxy1, proxy2`
- The **leftmost IP** is claimed to be the originating client — but it is user-supplied and unverified

**The spoofing vector:**
- A malicious client can send `X-Forwarded-For: 127.0.0.1` before the request hits your proxy
- If your app reads `request.headers['x-forwarded-for'].split(',')[0]`, it will see `127.0.0.1`
- This can bypass IP allowlists or inflate/deflate rate limit buckets

**Hardening strategies:**

- **Trust only your known proxy layer** — configure your app framework to only trust IPs belonging to your reverse proxies (e.g., `trusted_proxies` in Rails, `app.set('trust proxy', 1)` in Express)
- **Strip and rewrite at the edge** — have your reverse proxy *overwrite* (not append to) the XFF header before forwarding:
  ```nginx
  proxy_set_header X-Forwarded-For $remote_addr;
  ```
- **Use `X-Real-IP`** — a single-value header set exclusively by your proxy, harder to chain-spoof
- **Validate the header depth** — if you have exactly one proxy, the XFF list should have exactly one IP; reject or flag anomalies

---

## Practical Takeaway / Real-world Gotcha

> **Never read the raw `X-Forwarded-For` header without understanding your exact proxy topology.**

A common production incident pattern: rate limiting works in staging (direct connections) but fails in production because the app reads a spoofed leftmost IP instead of the proxy-verified one. Always test IP extraction *with* your load balancer in the loop, and lock down which layer is authoritative for the client IP before go-live.
