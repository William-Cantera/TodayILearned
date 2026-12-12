# TIL: Rate Limiting using Token Bucket Algorithm

*Date: 2026-12-11*

## Summary / Problem Statement

When building APIs or distributed services, uncontrolled request rates can overwhelm backends, cause cascading failures, or enable abuse. A naive "max N requests per second" counter resets abruptly, creating **burst windows** that bad actors can exploit. The **Token Bucket Algorithm** solves this by smoothing traffic while still allowing short, legitimate bursts.

---

## Key Concepts & Technical Details

**How it works:**
- A bucket holds a maximum of `N` tokens (the **capacity**).
- Tokens are added at a fixed **refill rate** (e.g., 10 tokens/second).
- Each incoming request **consumes one token**.
- If the bucket is empty, the request is **rejected or queued**.

**Core properties:**
- `capacity` — maximum burst size allowed at any instant.
- `refill_rate` — sustained throughput over time.
- `current_tokens` — tokens available right now.

**Pseudocode sketch:**
```python
def allow_request(bucket):
    now = current_time()
    elapsed = now - bucket.last_refill
    bucket.tokens = min(
        bucket.capacity,
        bucket.tokens + elapsed * bucket.refill_rate
    )
    bucket.last_refill = now

    if bucket.tokens >= 1:
        bucket.tokens -= 1
        return True   # allow
    return False      # reject
```

**Comparison to Fixed Window counters:**
| Feature | Fixed Window | Token Bucket |
|---|---|---|
| Burst handling | Poor (edge spikes) | Controlled |
| Smoothness | Abrupt resets | Gradual refill |
| Implementation | Simple | Slightly more complex |

---

## Practical Takeaway / Real-world Gotcha

- **Redis is your friend** — Store `tokens` and `last_refill` in Redis with atomic Lua scripts to avoid race conditions in distributed environments.
- **Gotcha — clock skew:** In multi-node setups, inconsistent clocks can cause tokens to refill at different rates per node. Use a centralized time source or a shared store.
- **Gotcha — capacity tuning:** Setting `capacity == refill_rate` eliminates bursting entirely, essentially becoming a leaky bucket. Make sure your capacity intentionally reflects acceptable burst tolerance.
- Real-world usage: **AWS API Gateway**, **Nginx** (`limit_req`), and **Stripe's API** all use token-bucket-style rate limiting under the hood.
