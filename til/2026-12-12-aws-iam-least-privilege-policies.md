# TIL: AWS IAM Least Privilege Policies

*Date: 2026-12-12*

## Summary / Problem Statement

Granting overly broad IAM permissions (like `*` on all actions and resources) is one of the most common AWS security mistakes. It feels convenient early on, but it creates massive blast radius if credentials are ever leaked or a role is misconfigured. Least privilege means granting *only* the permissions required to perform a specific task — nothing more.

---

## Key Concepts & Technical Details

- **Effect, Action, Resource** — Every IAM policy statement has these three core fields. Least privilege means being explicit about all three rather than defaulting to wildcards.

- **Identity-based vs. Resource-based policies** — Identity-based policies attach to users/roles; resource-based policies (e.g., S3 bucket policies) attach to the resource itself. Both must allow an action for cross-account access to succeed.

- **Permission Boundaries** — A guardrail mechanism that sets the *maximum* permissions an identity can have, even if their policy grants more. Useful for delegating role creation safely.

- **IAM Access Analyzer** — AWS-native tool that generates least-privilege policy suggestions based on actual CloudTrail activity. It identifies unused permissions over a configurable time window (up to 90 days).

- **Condition Keys** — Add context-aware restrictions to policies using conditions like `aws:SourceIp`, `aws:RequestedRegion`, or `s3:prefix`. These dramatically reduce attack surface without breaking functionality.

- **Service Control Policies (SCPs)** — In AWS Organizations, SCPs act as organization-wide guardrails, preventing even admin-level roles from performing restricted actions.

---

## Practical Takeaway / Real-world Gotcha

> **Start with AWS-managed policies for prototyping, but never ship them to production.**

A common trap: a developer uses `AmazonS3FullAccess` to unblock themselves during development, and it quietly makes it into a production Lambda execution role. That role can now read, write, and delete *every* S3 bucket in the account.

**Better workflow:**
- Enable CloudTrail from day one
- Use **IAM Access Analyzer** to review what permissions were *actually used* after a sprint
- Scope policies down to specific ARNs and actions before merging infrastructure code
- Treat overly-permissive IAM policies as a **failing CI check**, not a warning
