# TIL: Optimistic vs Pessimistic Concurrency Locking

*Date: 2027-01-01*

## Summary / Problem Statement

When multiple users or processes try to read and update the same data simultaneously, you risk **lost updates** and **data corruption**. Two fundamental strategies exist for handling this: **optimistic** and **pessimistic** concurrency control. Choosing the wrong one for your workload can tank performance or cause subtle data bugs.

---

## Key Concepts & Technical Details

### Pessimistic Locking
Assumes conflicts **will** happen, so it prevents them upfront by locking the resource before reading or writing.

- Acquires a database lock (e.g., `SELECT ... FOR UPDATE`) at read time
- Other transactions are **blocked** until the lock is released
- Safe for high-contention scenarios (e.g., inventory deduction, financial debits)
- Risk: can cause **deadlocks** and reduced throughput under heavy load

```sql
-- Pessimistic: lock the row immediately
SELECT balance FROM accounts WHERE id = 42 FOR UPDATE;
UPDATE accounts SET balance = balance - 100 WHERE id = 42;
```

### Optimistic Locking
Assumes conflicts are **rare**, so it allows concurrent reads and only checks for conflicts at write time.

- Uses a **version column** (integer or timestamp) on each row
- At update time, verifies the version hasn't changed since the read
- If the version mismatches → transaction is **rejected**, and the caller retries
- Risk: **retry storms** under high contention

```sql
-- Optimistic: check version at write time
UPDATE accounts
SET balance = balance - 100, version = version + 1
WHERE id = 42 AND version = 7; -- fails silently if version changed
```

> Check `rows affected` — if `0`, a conflict occurred and you must retry.

---

## Practical Takeaway / Real-world Gotcha

- Use **pessimistic** locking when conflicts are frequent and retries are expensive (e.g., seat reservations, payment processing).
- Use **optimistic** locking when reads vastly outnumber writes and conflicts are rare (e.g., CMS content edits, user profile updates).
- **Gotcha:** Optimistic locking in ORMs (like Hibernate or ActiveRecord) silently fails if you forget to check the affected row count — your "successful" update may have written nothing.
