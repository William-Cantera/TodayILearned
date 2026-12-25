# TIL: AWS IAM Least Privilege Policies

*Date: 2026-12-24*

## Summary / Problem Statement

Granting overly broad IAM permissions (e.g., `"Action": "*"` or attaching `AdministratorAccess` to a Lambda role) is one of the most common AWS security mistakes. Today I dug into how to properly scope IAM policies using the **least privilege principle** — giving an identity only the permissions it needs, nothing more.

---

## Key Concepts & Technical Details

**Least Privilege** means starting with zero permissions and adding only what is explicitly required.

- **IAM Policy Structure** — Every policy is built from statements containing:
  - `Effect`: `Allow` or `Deny`
  - `Action`: specific API calls (e.g., `s3:GetObject`)
  - `Resource`: the exact ARN(s) the action applies to
  - `Condition`: optional constraints (e.g., MFA required, IP range)

- **Resource-Level Scoping** — Instead of `"Resource": "*"`, target exact ARNs:
  ```json
  "Resource": "arn:aws:s3:::my-bucket/uploads/*"
  ```

- **IAM Access Analyzer** — Automatically reviews policies and flags overly permissive rules or unused permissions. Run it regularly, especially before production deployments.

- **Permission Boundaries** — A guardrail that caps the *maximum* permissions a role can have, even if its attached policies are broader. Useful for delegating role creation to developers safely.

- **Service Control Policies (SCPs)** — At the AWS Organizations level, SCPs enforce account-wide permission ceilings regardless of individual IAM policies.

- **IAM Policy Simulator** — Test what a principal can and cannot do before deploying changes.

---

## Practical Takeaway / Real-world Gotcha

> **Gotcha:** Wildcard actions on a specific resource still expose more than you think.

A policy like `"Action": "s3:*"` on a single bucket still grants `s3:DeleteBucket` and `s3:PutBucketPolicy` — both destructive. Always enumerate only the actions your workload actually calls.

**Workflow to adopt:**
- Enable **CloudTrail** → let the service run for a few days
- Use **IAM Access Analyzer with CloudTrail data** to generate a least-privilege policy based on *actual* usage
- Replace the broad policy with the generated one and iterate

Start permissive during development, but **tighten before merge to `main`**.
