# TIL: AWS IAM Least Privilege Policies

*Date: 2026-12-24*

## Summary / Problem Statement

Granting overly broad IAM permissions (e.g., `"Action": "*"` or `"Resource": "*"`) is one of the most common AWS security mistakes. When a role or user is compromised, excessive permissions dramatically expand the blast radius. The **principle of least privilege** means granting only the exact permissions needed — nothing more.

---

## Key Concepts & Technical Details

- **IAM Policy Structure**: Policies are JSON documents with `Effect`, `Action`, `Resource`, and optional `Condition` blocks. Every element you tighten reduces exposure.

- **Least Privilege in Practice**:
  - Scope `Action` to specific API calls (e.g., `s3:GetObject` instead of `s3:*`)
  - Scope `Resource` to specific ARNs (e.g., `arn:aws:s3:::my-bucket/*` instead of `*`)
  - Use `Condition` keys to restrict by IP, MFA status, or request time

- **IAM Access Analyzer**: AWS's built-in tool that generates **policy recommendations** based on actual CloudTrail activity. It can auto-generate a least-privilege policy from real usage over a time window.

- **Permission Boundaries**: A guardrail layer that caps the *maximum* permissions an identity can have, even if their policy grants more. Critical for delegated admin scenarios.

- **Service Control Policies (SCPs)**: In AWS Organizations, SCPs act as organization-wide guardrails — they don't grant permissions but *limit* what member accounts can do.

---

## Practical Takeaway / Real-world Gotcha

> **Gotcha**: IAM policies are *additive* — if a user belongs to multiple groups, all permissions combine. A tightly scoped inline policy means nothing if a permissive group policy overrides it.

**Actionable steps:**

- Start with **AWS Managed Policies** for speed, then refine with customer-managed policies once usage patterns are clear
- Run **IAM Access Analyzer** after 2–4 weeks of production traffic to right-size permissions based on evidence
- Regularly audit with `aws iam generate-service-last-accessed-details` to identify and remove stale permissions
- Never attach `AdministratorAccess` to application roles — reserve it for break-glass human users only

Least privilege is a *process*, not a one-time configuration.
