# TIL: Bypassing WAFs via Character Encoding

*Date: 2026-12-09*

## Summary / Problem Statement

Web Application Firewalls (WAFs) are a common first line of defense against injection attacks. However, they can often be bypassed when an attacker leverages alternative character encodings that the WAF fails to normalize before inspection — while the backend application happily decodes and executes the payload.

---

## Key Concepts & Technical Details

WAFs inspect raw request data. If the payload is encoded in a way the WAF doesn't understand but the target application does, the malicious content slips through undetected.

**Common encoding techniques used to bypass WAFs:**

- **URL Encoding (Percent Encoding)**
  - `<script>` → `%3Cscript%3E`
  - Double encoding: `%3C` → `%253C` (the `%` itself is encoded)

- **HTML Entity Encoding**
  - `<` → `&lt;` or `&#60;` or `&#x3C;`
  - Browsers decode these; WAFs may not check all variants

- **Unicode / UTF-8 Overlong Encoding**
  - Some parsers accept non-canonical UTF-8 sequences (e.g., representing `/` as `%c0%af`)
  - Historically exploited in Apache and IIS path traversal attacks

- **Base64 in Specific Contexts**
  - Parameters passed to `eval()` or `atob()` in JavaScript contexts can carry encoded payloads

- **Case & Whitespace Manipulation (combined with encoding)**
  - `%09` (tab), `%0a` (newline) can break tokenization in WAF regex patterns

**Why it works:**

WAFs often perform a single-pass inspection on the raw input. The backend (web server, framework, database driver) may perform *multiple decode passes*, creating a gap where a normalized payload emerges only after WAF inspection.

---

## Practical Takeaway / Real-world Gotcha

> **Never rely on a WAF as your only layer of defense.**

- Configure your WAF to **recursively decode/normalize** inputs before pattern matching — most enterprise WAFs (ModSecurity, AWS WAF) support this but it must be explicitly enabled.
- Apply **input validation and parameterized queries at the application layer** regardless of WAF coverage.
- During penetration testing, always fuzz with encoded variants — a payload that fails in plaintext often succeeds with one layer of URL encoding.
- Log and alert on **decoding anomalies** (e.g., double-encoded characters in normal traffic are rare and suspicious).
