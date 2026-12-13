"""
Today I Learned Example: Rate Limiting using Token Bucket Algorithm
Date: 2026-12-12
"""

# Rate Limiting using Token Bucket Algorithm
#
# WHAT IT IS:
# The Token Bucket algorithm controls how frequently operations can be performed.
# Imagine a bucket that holds tokens. Tokens are added at a fixed rate up to a
# maximum capacity. Each operation consumes one token. If no tokens are available,
# the request is either rejected or must wait.
#
# WHEN TO USE IT:
# - Limiting API calls to external services (e.g., 100 requests/minute)
# - Preventing abuse or overload in web servers
# - Controlling resource consumption in distributed systems
# - Throttling background jobs or batch processing
#
# BEST PRACTICES:
# - Use thread-safe locking when sharing a limiter across threads
# - Prefer rejection over blocking in latency-sensitive systems
# - Log or monitor rejected requests to detect abuse patterns
# - Tune capacity and refill rate based on real usage metrics

import time
import threading
import random

class TokenBucket:
    """Thread-safe Token Bucket rate limiter."""

    def __init__(self, capacity: float, refill_rate: float):
        """
        Args:
            capacity:    Maximum number of tokens the bucket can hold.
            refill_rate: Tokens added per second (e.g., 5.0 = 5 tokens/sec).
        """
        self.capacity = capacity
        self.refill_rate = refill_rate
        self._tokens = capacity          # Start full
        self._last_refill = time.monotonic()
        self._lock = threading.Lock()    # Ensures thread safety

    def _refill(self):
        """Calculate and add tokens earned since the last check."""
        now = time.monotonic()
        elapsed = now - self._last_refill
        new_tokens = elapsed * self.refill_rate
        # Cap tokens at bucket capacity to prevent unlimited accumulation
        self._tokens = min(self.capacity, self._tokens + new_tokens)
        self._last_refill = now

    def consume(self, tokens: float = 1.0) -> bool:
        """
        Attempt to consume tokens from the bucket.

        Returns:
            True  if tokens were available and consumed (request allowed).
            False if not enough tokens (request should be rejected/retried).
        """
        with self._lock:
            self._refill()
            if self._tokens >= tokens:
                self._tokens -= tokens
                return True             # Request allowed
            return False                # Rate limit exceeded

    @property
    def available_tokens(self) -> float:
        with self._lock:
            self._refill()
            return round(self._tokens, 2)


def simulate_requests(limiter: TokenBucket, num_requests: int, interval: float):
    """Simulate a client sending requests at a given interval."""
    allowed = 0
    rejected = 0

    print(f"\n{'='*55}")
    print(f"Sending {num_requests} requests every {interval:.2f}s | "
          f"Bucket: capacity={limiter.capacity}, rate={limiter.refill_rate}/s")
    print(f"{'='*55}")

    for i in range(1, num_requests + 1):
        success = limiter.consume()
        status = "ALLOWED  ✓" if success else "REJECTED ✗"
        if success:
            allowed += 1
        else:
            rejected += 1
        print(f"  Request #{i:02d} | {status} | Tokens left: {limiter.available_tokens}")
        time.sleep(interval)

    print(f"\nResult: {allowed} allowed, {rejected} rejected out of {num_requests} requests.")


if __name__ == "__main__":
    # Scenario 1: Burst of requests faster than the refill rate
    # Bucket holds 5 tokens, refills at 2 tokens/sec
    # Requests arrive every 0.1s — far too fast, most will be rejected
    fast_limiter = TokenBucket(capacity=5, refill_rate=2.0)
    simulate_requests(fast_limiter, num_requests=10, interval=0.1)

    # Scenario 2: Requests paced slower than the refill rate
    # Same bucket, but requests arrive every 0.6s — tokens refill fast enough
    slow_limiter = TokenBucket(capacity=5, refill_rate=2.0)
    simulate_requests(slow_limiter, num_requests=10, interval=0.6)
