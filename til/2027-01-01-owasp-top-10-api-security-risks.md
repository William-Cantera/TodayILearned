# TIL: OWASP Top 10 API Security Risks

*Date: 2027-01-01*

## Summary / Problem Statement

APIs are the backbone of modern applications, but they introduce unique attack surfaces that traditional web security guidance doesn't fully address. OWASP maintains a dedicated **API Security Top 10** list to help engineers understand and mitigate the most critical risks specific to API design and consumption.

---

## Key Concepts & Technical Details

The OWASP API Security Top 10 (2023 edition) highlights these critical risk categories:

- **API1 - Broken Object Level Authorization (BOLA):** Attackers manipulate object IDs in requests to access other users' data. The most common and impactful API flaw.
- **API2 - Broken Authentication:** Weak token handling, missing expiry, or poor credential management allows account takeover.
- **API3 - Broken Object Property Level Authorization:** Exposing or allowing writes to object properties the caller shouldn't access (previously split into "Excessive Data Exposure" and "Mass Assignment").
- **API4 - Unrestricted Resource Consumption:** No rate limiting on endpoints allows DoS attacks or runaway cloud billing.
- **API5 - Broken Function Level Authorization:** Admin-only endpoints are accessible to regular users due to missing role checks.
- **API6 - Unrestricted Access to Sensitive Business Flows:** Automated abuse of legitimate flows (e.g., bulk purchasing, scraping).
- **API7 - Server-Side Request Forgery (SSRF):** User-supplied URLs cause the server to make unintended internal requests.
- **API8 - Security Misconfiguration:** Default credentials, verbose error messages, open CORS policies, or missing TLS.
- **API9 - Improper Inventory Management:** Shadow or deprecated API versions left running and unpatched.
- **API10 - Unsafe Consumption of APIs:** Trusting third-party API responses without validation, leading to injection or data integrity issues.

---

## Practical Takeaway / Real-world Gotcha

> **BOLA is deceptively simple to introduce and hard to catch in code review.**

A common gotcha: an endpoint like `GET /invoices/{id}` fetches the record by ID but only checks *if the user is authenticated*, not *if the user owns that invoice*. Add object-ownership checks at the **data access layer**, not just the route middleware. Pair this with automated security scanning (e.g., OWASP ZAP, 42Crunch) in your CI pipeline to catch authorization gaps before they reach production.
