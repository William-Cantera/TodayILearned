# TIL: Rate Limiting using Token Bucket Algorithm

*Date: 2026-12-14*

## Summary / Problem Statement

When building APIs or distributed services, uncontrolled request rates can exhaust resources, degrade performance, or enable abuse. A naive "max N requests per second" counter resets abruptly, causing **thundering herd** problems at boundary intervals. The **Token Bucket Algorithm** solves this with a smoother, more flexible approach to rate limiting.

---

## Key Concepts & Technical Details

The algorithm models a bucket that holds tokens up to a maximum capacity:

- **Tokens** are added to the bucket at a fixed **refill rate** (e.g., 10 tokens/second).
- Each incoming request **consumes one token** (or more, for weighted operations).
- If the bucket has tokens available, the request is **allowed**; otherwise, it is **rejected or queued**.
- The bucket has a **maximum capacity**, preventing unbounded token accumulation.

**Core properties:**

| Property | Effect |
|---|---|
| `capacity` | Maximum burst size allowed |
| `refill_rate` | Sustained throughput over time |
| `current_tokens` | Instantaneous availability |

**Pseudo-logic:**

```
tokens = min(capacity, tokens + (elapsed_time * refill_rate))
if tokens >= request_cost:
    tokens -= request_cost
    allow request
else:
    deny request
```

This naturally **allows short bursts** (up to `capacity`) while enforcing a **long-term average** equal to `refill_rate`. It differs from the *Leaky Bucket*, which enforces a strictly constant output rate with no burst tolerance.

---

## Practical Takeaway / Real-world Gotcha

- **Distributed systems gotcha:** If you run multiple service instances, token state must live in a **shared store** (e.g., Redis). A naive Lua script in Redis can implement atomic token checks without race conditions.
- **Clock drift matters:** Refill calculations depend on `elapsed_time`. On distributed nodes, clock skew can cause inconsistent token grants — prefer a monotonic clock source.
- **Burst ≠ free pass:** A high `capacity` lets clients spike aggressively right after a quiet period. Tune `capacity` conservatively relative to what your backend can actually absorb.
- Common production use: **AWS API Gateway**, **Nginx** (`limit_req`), and **Envoy** all implement variants of this algorithm under the hood.
