# TIL: Database Connection Pool Exhaustion Mitigation

*Date: 2026-12-18*

## Summary / Problem Statement

Under high traffic, applications can grind to a halt not because the database is overloaded, but because all available connections in the pool are checked out and none are being returned. New requests queue up, timeouts cascade, and the whole system appears down — even though the DB itself is healthy.

## Key Concepts & Technical Details

**Connection Pool Basics**
- A pool maintains a fixed set of reusable DB connections (e.g., min: 5, max: 20)
- Each request borrows a connection, executes a query, then returns it
- Exhaustion occurs when all `max` connections are in use and new requests wait beyond the configured timeout

**Common Root Causes**
- **Long-running queries** holding connections open far too long
- **Forgotten transactions** — code that opens a transaction but never commits or rolls back (especially in error paths)
- **N+1 query patterns** — hundreds of small queries per request multiplying connection demand
- **Misconfigured pool size** relative to actual DB `max_connections`
- **Leaked connections** — exceptions thrown before `connection.close()` or missing `finally` blocks

**Mitigation Strategies**
- Set a **connection checkout timeout** (e.g., 3–5s) to fail fast rather than queue indefinitely
- Use **connection leak detection** (HikariCP's `leakDetectionThreshold`, SQLAlchemy's `pool_pre_ping`)
- Tune `max_pool_size` carefully — pool size × app instances must stay **below** the DB's `max_connections`
- Enforce **query timeouts** at the driver level to prevent long-running queries from hoarding connections
- Use `try/finally` or context managers (`with db.connect() as conn`) to guarantee connection release
- Consider **PgBouncer** or similar connection proxies to multiplex thousands of app connections onto fewer real DB connections

## Practical Takeaway / Real-world Gotcha

> A pool size of 100 on 10 app instances = 1,000 potential connections. If your Postgres `max_connections` is 500, you **will** hit `FATAL: remaining connection slots are reserved` under load.

Always calculate **total possible connections = pool_max × instance_count** and leave headroom for admin/monitoring connections. Monitor `pool.waitingCount` as a leading indicator — it spikes *before* errors surface in logs.
