# TIL: Supply Chain Security: SLSA Framework

*Date: 2026-11-30*

## Summary / Problem Statement

Modern software relies on complex dependency chains — your app might be secure, but what about the build system, the CI pipeline, or the third-party packages it consumes? Supply chain attacks (like the SolarWinds or `event-stream` npm incidents) exploit this blind spot. The **SLSA framework** (Supply-chain Levels for Software Artifacts, pronounced "salsa") provides a structured way to reason about and improve artifact integrity.

---

## Key Concepts & Technical Details

**SLSA** is a security framework from Google (now a joint OpenSSF project) that defines four progressive trust levels:

- **SLSA Level 1** — Build process is documented and scripted; provenance is generated (but not verified).
- **SLSA Level 2** — Source is version-controlled; provenance is signed by the build service.
- **SLSA Level 3** — Build environment is hardened; the build service is audited and isolated from developer influence.
- **SLSA Level 4 (legacy)** — Two-person review, hermetic/reproducible builds. *(Note: the v1.0 spec restructured this into separate tracks.)*

**Provenance** is the core artifact: a signed, machine-readable attestation describing:
- *What* was built (digest of the output)
- *How* it was built (build system, steps, flags)
- *From what* (source commit, dependencies)

Tools and integrations to know:
- **`slsa-github-generator`** — GitHub Actions workflow that produces SLSA-compliant provenance automatically.
- **`cosign` / Sigstore** — Used to sign and verify provenance attestations.
- **`slsa-verifier`** — CLI tool to verify an artifact's provenance before trusting it.

---

## Practical Takeaway / Real-world Gotcha

> Generating provenance is easy. **Verifying it in your deployment pipeline is the actual security win** — and most teams skip this step.

- Simply adding `slsa-github-generator` gives you Level 2/3 provenance, but if nothing downstream *checks* it, attackers can still swap artifacts.
- Wire `slsa-verifier verify-artifact` into your CD pipeline or admission controller *before* deploying.
- Watch out for **SLSA level washing** — a library claiming "SLSA 3" but using a self-hosted, unaudited runner effectively provides much weaker guarantees than advertised.
