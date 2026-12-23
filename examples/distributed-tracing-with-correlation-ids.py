"""
Today I Learned Example: Distributed Tracing with Correlation IDs
Date: 2026-12-22
"""

# Distributed Tracing with Correlation IDs
# =============================================
# This pattern assigns a unique ID to each request/operation so you can
# trace its journey across multiple services, functions, or log entries.
#
# WHEN TO USE IT:
#   - Microservices architectures where a single request touches many services
#   - Async systems where log lines from different operations interleave
#   - Debugging production issues by filtering logs by correlation ID
#   - Auditing and compliance — trace every action back to its origin
#
# BEST PRACTICES:
#   - Generate IDs at the entry point (API gateway, main handler, etc.)
#   - Propagate IDs in HTTP headers (e.g., X-Correlation-ID)
#   - Always log the correlation ID alongside every message
#   - Use context variables (contextvars) so IDs are thread/async-safe

import uuid
import logging
import contextvars
import time
from datetime import datetime

# --- Context Variable Setup ---
# contextvars.ContextVar holds a value per-execution-context (thread, coroutine).
# This means each concurrent request gets its own isolated correlation ID
# without needing to pass it explicitly through every function call.
correlation_id: contextvars.ContextVar[str] = contextvars.ContextVar(
    "correlation_id", default="no-correlation-id"
)

# --- Custom Log Formatter ---
# Automatically injects the correlation ID into every log record,
# so you never forget to include it manually.
class CorrelationFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        record.correlation_id = correlation_id.get()
        return super().format(record)

# --- Logger Configuration ---
handler = logging.StreamHandler()
handler.setFormatter(CorrelationFormatter(
    fmt="%(asctime)s [%(correlation_id)s] %(levelname)s — %(message)s",
    datefmt="%H:%M:%S"
))
logger = logging.getLogger("tracer")
logger.addHandler(handler)
logger.setLevel(logging.DEBUG)

# --- Context Manager for Tracing a Request ---
# Sets the correlation ID for the duration of a block, then restores the old value.
# This is important for nested spans or when reusing threads from a pool.
class trace:
    def __init__(self, name: str, cid: str = None):
        self.name = name
        self.cid = cid or str(uuid.uuid4())  # Generate a new ID if none provided
        self._token = None                    # Stores the reset token from ContextVar

    def __enter__(self):
        # Set the correlation ID in the current context and save the reset token
        self._token = correlation_id.set(self.cid)
        logger.info(f">>> START span: {self.name}")
        self._start = time.monotonic()
        return self.cid  # Caller can use this ID to pass to downstream services

    def __exit__(self, exc_type, exc_val, exc_tb):
        elapsed = (time.monotonic() - self._start) * 1000
        if exc_type:
            logger.error(f"<<< FAILED span: {self.name} ({elapsed:.1f}ms) — {exc_val}")
        else:
            logger.info(f"<<< END span: {self.name} ({elapsed:.1f}ms)")
        # Restore the previous correlation ID (crucial for nested spans)
        correlation_id.reset(self._token)
        return False  # Do not suppress exceptions

# --- Simulated Service Functions ---
# These represent different microservices or layers in your application.
# Notice they never receive the correlation ID as a parameter — it flows automatically.

def fetch_user(user_id: int):
    logger.debug(f"Fetching user {user_id} from database")
    time.sleep(0.01)  # Simulate I/O
    return {"id": user_id, "name": "Alice"}

def call_payment_service(amount: float):
    logger.debug(f"Calling payment service for ${amount:.2f}")
    time.sleep(0.02)  # Simulate network call
    if amount > 1000:
        raise ValueError("Amount exceeds single-transaction limit")
    return {"status": "approved", "amount": amount}

def send_notification(user: dict):
    logger.debug(f"Sending confirmation email to {user['name']}")
    time.sleep(0.005)

# --- Demo: Simulating Two Concurrent Requests ---
print("\n=== Distributed Tracing Demo ===\n")

# Request 1: Normal checkout flow
with trace("checkout-request", cid="req-aaa-111") as cid:
    logger.info(f"Processing order for user 42 (propagate ID '{cid}' to downstream calls)")
    with trace("fetch-user", cid=cid):
