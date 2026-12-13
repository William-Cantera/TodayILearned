# TIL: Optimistic vs Pessimistic Concurrency Locking

*Date: 2026-12-12*

## Summary / Problem Statement

When multiple users or processes try to read and update the same data simultaneously, you risk **lost updates** and **data corruption**. Two fundamental strategies exist for handling this: **optimistic** and **pessimistic** concurrency control. Choosing the wrong one for your workload can tank performance or introduce subtle data bugs.

---

## Key Concepts & Technical Details

### Pessimistic Locking
- **Assumes conflicts are likely** — locks the resource before reading or writing.
- Uses database-level locks: `SELECT ... FOR UPDATE` in SQL.
- Other transactions **block** until the lock is released.
- Best suited for **high-contention** scenarios (e.g., inventory deductions, financial ledgers).
- Risk: **deadlocks** if two transactions lock resources in opposite orders.

### Optimistic Locking
- **Assumes conflicts are rare** — reads without locking, then validates before writing.
- Typically implemented with a **version column** (integer or timestamp):
  ```sql
  UPDATE orders
  SET status = 'shipped', version = version + 1
  WHERE id = 42 AND version = 7;
  ```
- If `0 rows affected` → another process already modified the record → **retry or surface an error**.
- Best suited for **low-contention, read-heavy** workloads (e.g., user profile updates, CMS content).

### Quick Comparison

| | Pessimistic | Optimistic |
|---|---|---|
| Conflict assumption | High | Low |
| Blocking | Yes | No |
| Throughput under low contention | Lower | Higher |
| Risk | Deadlocks | Stale write failures |

---

## Practical Takeaway / Real-world Gotcha

> **Don't default to pessimistic locking "just to be safe."**

A common mistake is reaching for `SELECT FOR UPDATE` everywhere, which serializes reads unnecessarily and creates a throughput bottleneck under moderate load.

- **Gotcha with optimistic locking:** ORMs like Hibernate or ActiveRecord support version columns natively — but if you bypass the ORM with a raw query, you silently skip the version check and lose protection entirely.
- **Rule of thumb:** Start optimistic. Switch to pessimistic only when retry storms or conflict rates become measurable problems in production.
