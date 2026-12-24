# TIL: Database Connection Pool Exhaustion Mitigation

*Date: 2026-12-23*

## Summary / Problem Statement

Connection pool exhaustion occurs when all available database connections in a pool are in use and new requests are forced to wait — or fail outright. This surfaces as cascading timeouts, slow queries piling up, and services becoming unresponsive under load, often masking the root cause entirely.

---

## Key Concepts & Technical Details

**What is a connection pool?**
A pool pre-creates a fixed set of database connections that are reused across requests, avoiding the overhead of opening a new TCP/auth handshake on every query.

**How exhaustion happens:**
- Pool size is too small for concurrent request volume
- Connections are held open during slow operations (e.g., external API calls mid-transaction)
- Leaked connections — code paths that never call `connection.close()` or `release()`
- Long-running transactions blocking connection return

**Key configuration parameters to tune:**
- `pool_size` / `maxPoolSize` — maximum open connections
- `min_idle` — connections kept warm at idle
- `connection_timeout` — how long a request waits before failing
- `max_lifetime` / `idle_timeout` — prevents stale connections from accumulating

**Mitigation strategies:**
- **Right-size the pool**: A common formula — `pool_size = (core_count * 2) + effective_spindle_count` — works as a starting baseline (HikariCP recommendation)
- **Fail fast over queue**: Set a short `connection_timeout` so errors surface immediately rather than queuing indefinitely
- **Release connections early**: Never hold a connection across non-DB work (HTTP calls, file I/O, etc.)
- **Use connection leak detection**: HikariCP's `leakDetectionThreshold`, SQLAlchemy's `pool_pre_ping`, etc.
- **Monitor pool metrics**: Track `active`, `idle`, and `pending` counts via Prometheus/Grafana or APM tooling

---

## Practical Takeaway / Real-world Gotcha

> Bigger pools are **not** always better.

Increasing `maxPoolSize` can actually worsen performance — the database itself has a connection limit, and too many concurrent connections cause context-switching overhead on the DB server side.

The real fix is usually **shorter connection hold times**, not more connections. Audit any transaction that touches external systems or sleeps, and extract that logic outside the DB transaction boundary.
