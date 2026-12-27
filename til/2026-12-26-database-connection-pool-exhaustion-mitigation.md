# TIL: Database Connection Pool Exhaustion Mitigation

*Date: 2026-12-26*

## Summary / Problem Statement

Connection pool exhaustion occurs when all available database connections are in use and new requests are forced to wait — or fail outright. This typically surfaces under high traffic, slow queries, or connection leaks, and can bring an otherwise healthy application to a halt.

---

## Key Concepts & Technical Details

**What is a connection pool?**
A connection pool maintains a set of reusable database connections, avoiding the overhead of creating a new TCP/auth handshake on every query.

**How exhaustion happens:**
- Pool size is too small for the request concurrency
- Connections are not released after use (leaks)
- Long-running transactions hold connections longer than expected
- Downstream DB slowness causes connections to pile up

**Mitigation strategies:**

- **Right-size your pool** — A common formula is `pool_size = (core_count * 2) + effective_spindle_count`. Bigger isn't always better; too many connections can overwhelm the DB itself.
- **Set connection timeouts** — Configure both `connect_timeout` and `checkout_timeout` so requests fail fast rather than queuing indefinitely.
- **Use a connection proxy / pooler** — Tools like **PgBouncer** (PostgreSQL) or **ProxySQL** (MySQL) sit between app and DB, multiplexing thousands of app connections onto a smaller set of real DB connections.
- **Monitor pool metrics** — Track `pool_size`, `checked_out`, `waiting_queue_depth`, and `connection_errors` as first-class observability signals.
- **Detect and fix leaks** — Ensure every connection is released in a `finally` block or via context managers (`with` in Python, `try-with-resources` in Java).
- **Apply query timeouts** — Prevent slow queries from monopolizing connections with `statement_timeout` (Postgres) or `MAX_EXECUTION_TIME` (MySQL).

---

## Practical Takeaway / Real-world Gotcha

> **Increasing pool size is almost never the real fix.**

A common mistake is bumping `max_pool_size` when alerts fire, which temporarily masks the symptom. If connections are leaking or queries are slow, a larger pool just delays the next exhaustion event. Always correlate pool metrics with query duration and active transaction counts before tuning. Add a **connection pooler at the infrastructure layer** early — retrofitting PgBouncer into production under load is not a fun afternoon.
