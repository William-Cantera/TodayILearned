# TIL: JWT Header Injection and Validation Flaws

*Date: 2026-12-25*

## Summary / Problem Statement

JSON Web Tokens (JWTs) are widely used for stateless authentication, but several well-known header manipulation attacks can completely bypass signature verification if the server-side validation logic isn't implemented carefully.

---

## Key Concepts & Technical Details

A JWT consists of three Base64URL-encoded parts: **header**, **payload**, and **signature**. The header declares the algorithm used to sign the token — and that's where things get dangerous.

**Algorithm Confusion (`alg: none`)**
- An attacker can modify the header to set `"alg": "none"`, stripping the signature entirely.
- Vulnerable libraries that blindly trust the `alg` field will accept the token as valid with no signature present.
- Fix: **always explicitly specify and enforce the expected algorithm** on the server; never accept `none`.

**RS256 → HS256 Downgrade Attack**
- If a server uses RS256 (asymmetric), its *public key* is often discoverable.
- An attacker switches `alg` to `HS256` (symmetric HMAC) and re-signs the token using the **public key as the HMAC secret**.
- A naive library that infers the algorithm from the token header will verify the HMAC with the public key — and succeed.
- Fix: pin the algorithm server-side; never derive it from the incoming token.

**`kid` (Key ID) Header Injection**
- The `kid` header hints which key the server should use for verification.
- If this value is passed unsanitized into a database query or file path lookup, it opens the door to **SQL injection** or **path traversal**.
- An attacker can point `kid` to a known file (e.g., `/dev/null`) and sign with an empty string as the secret.

---

## Practical Takeaway / Real-world Gotcha

> **Never let the token tell you how to validate itself.**

- Hardcode the accepted algorithm in your verification logic — don't read it from the token.
- Sanitize and whitelist `kid` values; never interpolate them directly into queries or filesystem paths.
- Use a well-maintained, security-audited JWT library and keep it updated — many historical CVEs stem from exactly these flaws (e.g., `node-jsonwebtoken`, `python-jose`).
- Treat the JWT header as **untrusted user input**, because it is.
