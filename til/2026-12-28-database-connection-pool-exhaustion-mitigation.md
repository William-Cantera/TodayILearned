# TIL: Database Connection Pool Exhaustion Mitigation

*Date: 2026-12-28*

## Summary / Problem Statement

Connection pool exhaustion occurs when all available database connections in a pool are in use and new requests must wait — or fail outright. This surfaces as cascading timeouts, slow queries, and application-wide outages that are surprisingly hard to diagnose under load.

---

## Key Concepts & Technical Details

**What is a connection pool?**
A pool maintains a fixed set of reusable database connections, avoiding the overhead of opening a new TCP/auth handshake on every query.

**How exhaustion happens:**
- Pool size is too small for concurrent request volume
- Connections are leaked (acquired but never released, often due to missing `finally` blocks or unhandled exceptions)
- Long-running transactions hold connections far longer than necessary
- N+1 query patterns multiply connection demand unexpectedly

**Mitigation strategies:**

- **Right-size the pool** — A common formula: `pool_size = (core_count * 2) + effective_spindle_count`. Avoid blindly setting it to 100+; larger pools can *increase* contention.
- **Set acquisition timeouts** — Never wait indefinitely. Fail fast and surface the error clearly rather than queuing requests silently.
- **Monitor pool metrics** — Track `active`, `idle`, and `waiting` counts. Alert before exhaustion, not after.
- **Use connection proxies / PgBouncer** — For PostgreSQL, a pooler like PgBouncer sits between app and DB, multiplexing thousands of app connections onto a small set of real DB connections.
- **Audit for leaks** — Enable pool leak detection (e.g., HikariCP's `leakDetectionThreshold`) to log connections held longer than expected.
- **Scope transactions tightly** — Open transactions as late as possible, close them as early as possible.

---

## Practical Takeaway / Real-world Gotcha

> Increasing pool size is almost never the right first fix.

A common mistake is bumping `max_pool_size` when alerts fire — this delays the symptom while masking a leak or an inefficient query pattern. Always check for unreleased connections first. Also watch out for **async frameworks** (e.g., FastAPI, Node.js): they can exhaust a pool rapidly because high concurrency is cheap, making leak windows much shorter and harder to spot.
