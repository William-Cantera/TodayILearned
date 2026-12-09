# TIL: JWT Header Injection and Validation Flaws

*Date: 2026-12-08*

## Summary / Problem Statement

JSON Web Tokens (JWTs) are widely used for stateless authentication, but subtle validation flaws in how servers process JWT headers can open the door to critical security vulnerabilities — including full authentication bypass.

---

## Key Concepts & Technical Details

A JWT consists of three Base64URL-encoded parts: **Header**, **Payload**, and **Signature**. The header declares the algorithm and, optionally, key metadata.

**Common attack vectors rooted in header injection:**

- **`alg: none` attack**
  - An attacker strips the signature and sets `"alg": "none"` in the header.
  - Vulnerable libraries that blindly trust the `alg` field will skip signature verification entirely.
  - Result: any forged payload is accepted as valid.

- **`jwk` header injection**
  - The JWT spec allows an optional `jwk` (JSON Web Key) field in the header, embedding the public key used for verification.
  - A flawed server that trusts the embedded `jwk` without validating it against an allowlist will verify the token against an *attacker-supplied* key — which the attacker also controls.

- **`jku` / `x5u` header injection**
  - Similar to `jwk`, these fields point to a **URL** hosting a key set.
  - If the server fetches keys from an attacker-controlled URL, the attacker can serve their own public key and sign tokens with the matching private key.

- **Algorithm confusion (RS256 → HS256)**
  - If a server accepts both asymmetric and symmetric algorithms, an attacker can switch `alg` to `HS256` and sign the token using the server's *public key* as the HMAC secret — which is often publicly accessible.

---

## Practical Takeaway / Real-world Gotcha

> **Never let the token tell you how to validate itself.**

- **Hardcode the expected algorithm** on the server side — never derive it from the token header.
- **Maintain an explicit allowlist** of trusted keys or key URLs; never fetch or trust keys embedded in the token.
- Use a well-maintained JWT library and **check for known CVEs** — many historical vulnerabilities stem from overly permissive header parsing.
- Validate `iss`, `aud`, and `exp` claims *in addition* to the signature.
