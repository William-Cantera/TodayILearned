# TIL: Database Connection Pool Exhaustion Mitigation

*Date: 2026-12-08*

## Summary / Problem Statement

Under high traffic, applications can exhaust their database connection pools, causing new requests to hang or fail with errors like `too many connections` or `connection timeout`. This often surfaces suddenly in production and can cascade into a full service outage if not mitigated quickly.

---

## Key Concepts & Technical Details

**What is a connection pool?**
- A pool maintains a fixed set of reusable database connections, avoiding the overhead of creating a new connection per request.
- Common libraries: HikariCP (Java), `pgbouncer` (PostgreSQL proxy), `SQLAlchemy` pool (Python), `pg` pool (Node.js).

**How exhaustion happens:**
- Pool size is too small for concurrent load.
- Connections are held too long (slow queries, missing `finally` blocks, unreleased transactions).
- A downstream bottleneck (slow DB, lock contention) causes requests to queue and pile up.

**Mitigation strategies:**

- **Right-size the pool** — A common formula: `pool_size = (core_count * 2) + effective_spindle_count`. Bigger isn't always better; oversizing stresses the DB.
- **Set connection timeouts** — Fail fast with a short `connectionTimeout` (e.g., 3–5s) rather than letting threads queue indefinitely.
- **Use a connection proxy** — Tools like **PgBouncer** (in transaction pooling mode) multiplex thousands of app connections onto a small DB-side pool.
- **Audit long-running queries** — Use `pg_stat_activity` or slow query logs to find connections being held open unnecessarily.
- **Circuit breakers** — Wrap DB calls with a circuit breaker (e.g., Resilience4j) to shed load before the pool empties.
- **Monitor pool metrics** — Track `active`, `idle`, and `pending` connection counts; alert before saturation, not after.

---

## Practical Takeaway / Real-world Gotcha

> **Gotcha:** Increasing pool size is the instinctive fix, but it often makes things *worse*. More connections mean more context switching and lock contention on the DB side, accelerating the slowdown that caused exhaustion in the first place.

The real fix is almost always **reducing connection hold time** — optimize slow queries, ensure transactions close promptly, and consider a pooling proxy at the infrastructure level before touching pool size limits.
