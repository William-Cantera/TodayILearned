# TIL: AWS IAM Least Privilege Policies

*Date: 2026-12-18*

## Summary / Problem Statement

When setting up AWS IAM permissions, it's tempting to attach broad policies like `AdministratorAccess` or `PowerUserAccess` to get things working quickly. This creates serious security risks — over-permissioned roles become high-value targets if credentials are compromised. Least privilege means granting **only the permissions required** to perform a specific task, nothing more.

---

## Key Concepts & Technical Details

**Least Privilege Principle**
- Every IAM identity (user, role, service) should have the *minimum* permissions needed to function.
- AWS evaluates permissions using an **explicit deny > explicit allow > implicit deny** hierarchy.

**Policy Types to Know**
- **Managed Policies** – AWS-managed or customer-managed; reusable across identities.
- **Inline Policies** – Embedded directly into a single identity; useful for strict one-to-one permission scoping.
- **Permission Boundaries** – Set a *maximum* permission ceiling for a role, even if broader policies are attached.

**Useful Tools for Scoping Permissions**
- **IAM Access Analyzer** – Identifies resources shared externally and validates policies against best practices.
- **IAM Policy Simulator** – Test what actions a policy actually allows before deploying.
- **AWS CloudTrail + Access Advisor** – Review *last accessed* data to identify and remove unused permissions over time.

**Key Policy Conditions to Use**
```json
"Condition": {
  "StringEquals": {
    "aws:RequestedRegion": "us-east-1"
  }
}
```
Conditions let you restrict permissions by region, IP range, MFA status, or resource tags — adding precision without writing separate policies.

---

## Practical Takeaway / Real-world Gotcha

> **Gotcha:** `s3:*` on a bucket ARN still allows `s3:ListAllMyBuckets` because that action operates at the **account level**, not the bucket level. You must separately deny or omit account-level S3 actions.

- Start with **AWS managed policies** as a reference, then scope down with customer-managed policies.
- Run Access Advisor quarterly — roles accumulate permissions over time as features ship.
- Prefer **roles over long-lived access keys**; short-lived STS credentials limit blast radius significantly.
