# TIL: OWASP Top 10 API Security Risks

*Date: 2026-12-13*

## Summary / Problem Statement

APIs are the backbone of modern applications, but they introduce unique security risks that differ from traditional web vulnerabilities. The OWASP API Security Top 10 specifically catalogs the most critical threats targeting APIs, helping engineers build defenses before attackers find the gaps.

---

## Key Concepts & Technical Details

The OWASP API Security Top 10 (2023 edition) highlights these critical risks:

- **API1 – Broken Object Level Authorization (BOLA):** APIs expose object IDs; failing to verify ownership lets attackers access other users' data by simply changing an ID in the request.
- **API2 – Broken Authentication:** Weak token handling, missing expiration, or flawed credential flows allow account takeovers.
- **API3 – Broken Object Property Level Authorization:** Returning or accepting more fields than necessary (over-fetching/mass assignment) exposes sensitive properties.
- **API4 – Unrestricted Resource Consumption:** No rate limiting on expensive operations (file uploads, DB queries) enables DoS or cost-exhaustion attacks.
- **API5 – Broken Function Level Authorization:** Admin-only endpoints left accessible to regular users due to missing role checks.
- **API6 – Unrestricted Access to Sensitive Business Flows:** Automated abuse of legitimate flows (e.g., bulk account creation, inventory scraping).
- **API7 – Server-Side Request Forgery (SSRF):** User-supplied URLs trigger internal requests, exposing cloud metadata endpoints or internal services.
- **API8 – Security Misconfiguration:** Default credentials, verbose error messages, open CORS policies, or unnecessary HTTP methods left enabled.
- **API9 – Improper Inventory Management:** Shadow or deprecated API versions (`/v1/`) still live in production without security controls.
- **API10 – Unsafe Consumption of APIs:** Trusting third-party API responses without validation, leading to injection or data integrity issues.

---

## Practical Takeaway / Real-world Gotcha

**BOLA is the silent killer.** It's the most common and easiest to miss because the endpoint *works correctly* — it just doesn't verify *who* should access the resource. A common gotcha: sequential integer IDs (`/orders/1042`) make enumeration trivial.

> **Fix it fast:** Always validate object ownership server-side, use UUIDs to reduce guessability, and add automated authorization tests to your CI pipeline — not just authentication tests.
