# TIL: Zero Trust Architecture Principles

*Date: 2026-12-31*

## Summary / Problem Statement

Traditional network security operates on a "castle-and-moat" model — once you're inside the perimeter, you're trusted. This breaks down catastrophically in modern environments with cloud workloads, remote employees, and SaaS applications. Zero Trust Architecture (ZTA) flips this assumption entirely: **never trust, always verify**.

---

## Key Concepts & Technical Details

Zero Trust is a security model, not a single product. It rests on a few core principles:

- **Verify Explicitly** — Authenticate and authorize every request using all available signals: identity, location, device health, service, workload, and data classification.
- **Least Privilege Access** — Grant the minimum permissions necessary, just-in-time (JIT) and just-enough-access (JEA). Avoid standing privileges wherever possible.
- **Assume Breach** — Design systems as if an attacker is already inside. Segment networks microscopically, encrypt traffic end-to-end, and monitor everything.

**Key technical components often involved:**

- **Identity Provider (IdP)** — The new perimeter. Tools like Okta, Azure AD, or Keycloak enforce MFA and conditional access policies.
- **Microsegmentation** — Isolate workloads so lateral movement is contained. East-west traffic is no longer implicitly trusted.
- **Device Posture Checks** — Validate that endpoints meet compliance standards (patched OS, disk encryption, EDR running) before granting access.
- **Continuous Monitoring & Analytics** — SIEM/SOAR pipelines detect anomalous behavior in real time rather than at login time only.

---

## Practical Takeaway / Real-world Gotcha

> **Gotcha:** Zero Trust is a *journey*, not a switch you flip.

Many teams make the mistake of implementing ZTA tooling (e.g., a service mesh with mTLS) without updating access policies — leaving overly broad permissions in place. The technology without the governance is just expensive complexity.

**Start here:**
1. Map your most sensitive data flows first.
2. Enforce MFA on all identities — no exceptions.
3. Audit service-to-service credentials; rotate and scope them down.
4. Treat your internal network with the same skepticism as the public internet.

Small, iterative improvements compound significantly over time.
