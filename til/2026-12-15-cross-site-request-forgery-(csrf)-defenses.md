# TIL: Cross-Site Request Forgery (CSRF) Defenses

*Date: 2026-12-15*

## Summary / Problem Statement

CSRF attacks trick an authenticated user's browser into sending unwanted requests to a web application — without the user's knowledge. Because browsers automatically attach cookies (including session tokens) to requests, a malicious third-party site can forge a legitimate-looking request on behalf of the victim.

---

## Key Concepts & Technical Details

**How the attack works:**
- User logs into `bank.com`, receiving a session cookie
- User visits `evil.com`, which contains a hidden `<img>` or `<form>` targeting `bank.com/transfer`
- The browser fires the request with the valid session cookie attached — the server can't distinguish it from a real request

**Primary defenses:**

- **Synchronizer Token Pattern (CSRF Token)**
  - Server generates a unique, unpredictable token per session (or per request)
  - Token is embedded in forms or headers and validated server-side
  - An attacker on `evil.com` cannot read the token due to the Same-Origin Policy

- **`SameSite` Cookie Attribute**
  - `SameSite=Strict` — cookie never sent on cross-site requests
  - `SameSite=Lax` — cookie sent on top-level navigations (GET), blocked on cross-origin POST/fetch
  - `SameSite=None` — requires `Secure`; opt-in to cross-site sending (use carefully)

- **Double Submit Cookie**
  - A random value is set as both a cookie and a request parameter; server verifies they match
  - Useful for stateless APIs where storing server-side tokens is inconvenient

- **`Origin` / `Referer` Header Validation**
  - Check that the request originates from your own domain
  - Treat missing or mismatched headers as suspicious

---

## Practical Takeaway / Real-world Gotcha

> **Don't rely on `SameSite=Lax` alone.** Older browsers (pre-2020) don't support it, and `Lax` still permits state-changing GET requests — which you should never use for mutations anyway.

- Combine CSRF tokens **with** `SameSite` cookies for defense-in-depth
- Frameworks like Django, Rails, and Spring Security include CSRF middleware — **make sure you haven't accidentally disabled it** for API routes
- SPAs using `Authorization: Bearer` headers instead of cookies are naturally CSRF-resistant, but verify your CORS policy is tight
