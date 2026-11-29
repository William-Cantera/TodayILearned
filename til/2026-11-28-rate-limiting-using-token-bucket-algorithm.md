# TIL: Rate Limiting using Token Bucket Algorithm

*Date: 2026-11-28*

## Summary / Problem Statement

When building APIs or distributed services, uncontrolled traffic can overwhelm your system — whether from a misbehaving client, a traffic spike, or a DDoS attempt. Rate limiting is the mechanism that enforces *how many requests* a client can make over time. The **Token Bucket Algorithm** is one of the most popular and flexible approaches to implement this.

---

## Key Concepts & Technical Details

The algorithm models a "bucket" that holds tokens, where each token represents permission to make one request.

**How it works:**

- The bucket has a **maximum capacity** (e.g., 100 tokens).
- Tokens are added at a **fixed refill rate** (e.g., 10 tokens/second).
- Each incoming request **consumes one token**.
- If the bucket has tokens → request is **allowed**, token is removed.
- If the bucket is **empty** → request is **rejected** (HTTP 429 Too Many Requests).

**Key properties:**

- **Bursting allowed:** A client can consume accumulated tokens all at once, enabling short bursts of traffic up to the bucket capacity.
- **Smooth average rate:** Over time, throughput is bounded by the refill rate, not just instantaneous limits.
- **Stateful per client:** Each user/IP/API key typically gets its own bucket, tracked in-memory or in Redis.

**Pseudocode sketch:**

```
tokens = min(capacity, tokens + (elapsed_time * refill_rate))
if tokens >= 1:
    tokens -= 1
    allow request
else:
    reject request
```

---

## Practical Takeaway / Real-world Gotcha

> **Gotcha:** Clock drift and distributed state are your enemies.

- In a **single-node** setup, storing bucket state in memory is simple and fast.
- In a **distributed** setup (multiple API servers), you must centralize state — typically in **Redis** using atomic Lua scripts or the `INCR` + TTL pattern to avoid race conditions.
- **Refill timing matters:** Lazy refill (calculate tokens only on request arrival using timestamps) is more efficient than running a background job.
- Always return `Retry-After` headers so clients can back off gracefully instead of hammering your service.
