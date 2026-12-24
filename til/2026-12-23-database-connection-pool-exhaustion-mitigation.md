# TIL: Database Connection Pool Exhaustion Mitigation

*Date: 2026-12-23*

## Summary / Problem Statement

Under high traffic, applications can grind to a halt not because the database is overwhelmed, but because all available connections in the pool are checked out and none are being returned. New requests queue up, timeouts cascade, and the whole service appears down — even though the DB itself is fine.

This is **connection pool exhaustion**, and it's a surprisingly common production incident.

---

## Key Concepts & Technical Details

**What is a connection pool?**
- A pool maintains a fixed set of reusable DB connections, avoiding the overhead of opening a new TCP connection per query.
- Common pool settings: `min_size`, `max_size`, `timeout`, `max_idle_time`.

**How exhaustion happens:**
- Long-running queries hold connections longer than expected.
- Application code opens a connection but fails to release it (missing `finally` block, unhandled exception, etc.).
- A sudden traffic spike creates more concurrent requests than `max_size` allows.
- N+1 query patterns silently multiply connection demand.

**Mitigation strategies:**
- **Set a checkout timeout** — fail fast rather than queue indefinitely. Surfacing errors early is better than silent degradation.
- **Cap `max_size` deliberately** — match it to what your DB can actually handle, not what your app wants.
- **Use connection validation** — stale/broken connections should be evicted before being handed out.
- **Monitor pool metrics** — track `pool_size`, `checked_out`, `overflow`, and `wait_time`. Alert before you hit the ceiling.
- **Audit long-running queries** — a single slow query can hold a connection and block dozens of others.
- **Consider PgBouncer or ProxySQL** — a connection pooler *in front of* your DB multiplexes connections at the infrastructure level.

---

## Practical Takeaway / Real-world Gotcha

> **Gotcha:** Increasing `max_size` feels like a fix but often just delays the problem — and can actually crash your database by opening too many concurrent connections.

The real fix is almost always **finding why connections aren't being released**, not allocating more of them. Add structured logging around connection acquisition and release early, before you're debugging this at 2 AM.
