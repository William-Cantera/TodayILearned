# TIL: Bypassing WAFs via Character Encoding

*Date: 2026-12-16*

## Summary / Problem Statement

Web Application Firewalls (WAFs) inspect incoming requests for malicious patterns — but they can be fooled when payloads are encoded in ways the WAF doesn't normalize before inspection, while the backend application does.

This mismatch between **what the WAF sees** and **what the server executes** is the core of encoding-based WAF bypass techniques.

---

## Key Concepts & Technical Details

**Why encoding tricks work:**
- WAFs perform signature matching on raw or partially-decoded input
- Backend frameworks (PHP, Java, Python, etc.) often decode input multiple times or accept non-standard encodings
- If the WAF only decodes once but the app decodes twice, the malicious payload is invisible at inspection time

**Common encoding techniques used in bypasses:**

- **Double URL Encoding**
  - `<script>` → `%3Cscript%3E` (standard) → `%253Cscript%253E` (double-encoded)
  - WAF decodes once → sees `%3Cscript%3E` (looks safe); app decodes again → executes `<script>`

- **Unicode / UTF-8 Overlong Encoding**
  - Characters represented with more bytes than necessary (e.g., `/` as `%c0%af`)
  - Some parsers normalize these; WAFs may not

- **HTML Entity Encoding**
  - `<` as `&lt;` or `&#60;` or `&#x3C;`
  - Dangerous inside HTML contexts where the browser decodes entities before execution

- **Mixed / Chained Encoding**
  - Combining URL + HTML encoding in a single payload to further confuse pattern matchers

- **Case & Whitespace Variations**
  - `SeLeCt` instead of `SELECT` for SQL injection, combined with encoding, bypasses case-insensitive regex rules

---

## Practical Takeaway / Real-world Gotcha

> **Never rely solely on a WAF as your security boundary.**

- WAFs are a *detection layer*, not a substitute for input validation and parameterized queries
- Always **normalize and decode input on the server side before validation** — apply security checks on the *final interpreted value*, not the raw string
- Test your WAF rules against encoded variants using tools like `sqlmap --tamper=charencode` or `Burp Suite`'s encoder
- A WAF bypass doesn't mean your app is exploitable — defense-in-depth (prepared statements, output encoding, CSP) is what actually stops the attack
