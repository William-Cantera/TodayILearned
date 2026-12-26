# TIL: Optimistic vs Pessimistic Concurrency Locking

*Date: 2026-12-25*

## Summary / Problem Statement

When multiple users or processes try to read and modify the same data simultaneously, conflicts can occur. Two fundamental strategies exist for handling this: **optimistic** and **pessimistic** concurrency control. Choosing the wrong one for your use case can lead to either poor performance or silent data corruption.

---

## Key Concepts & Technical Details

### Pessimistic Locking
- **Assumes conflicts are likely** — locks the resource before reading or writing.
- Uses database-level locks (e.g., `SELECT ... FOR UPDATE` in SQL).
- Prevents other transactions from accessing the row until the lock is released.
- **Pros:** Strong consistency guarantee; no wasted work from retries.
- **Cons:** Can cause deadlocks; reduces throughput under high concurrency; locks held across network round trips are dangerous.

### Optimistic Locking
- **Assumes conflicts are rare** — no lock is acquired upfront.
- Typically implemented with a **version column** (integer or timestamp) on the row.
- At write time, the query checks that the version hasn't changed since the read:
  ```sql
  UPDATE orders
  SET status = 'shipped', version = version + 1
  WHERE id = 42 AND version = 7;
  ```
- If `0 rows affected`, a conflict was detected — the application retries or surfaces an error.
- **Pros:** High throughput; no lock contention; works well across distributed systems.
- **Cons:** Requires retry logic; poor fit for high-contention scenarios (many retries = wasted work).

---

## Practical Takeaway / Real-world Gotcha

> **Pick your strategy based on contention, not habit.**

- Use **pessimistic locking** for high-contention resources (e.g., inventory decrement, seat booking) where the cost of a failed transaction is high.
- Use **optimistic locking** for low-contention, read-heavy workflows (e.g., user profile updates, CMS edits).

**Gotcha:** ORMs like Hibernate or ActiveRecord support optimistic locking automatically via a `version` field — but if you bypass the ORM and write raw SQL, the version check is silently skipped, leaving you vulnerable to lost updates with no error raised.
