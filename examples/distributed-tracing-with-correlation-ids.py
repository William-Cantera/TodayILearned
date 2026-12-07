"""
Today I Learned Example: Distributed Tracing with Correlation IDs
Date: 2026-12-06
"""

# Distributed Tracing with Correlation IDs
#
# WHAT IT DOES:
# Assigns a unique ID (correlation ID) to each request/operation that flows
# through multiple services or functions. Every log message includes this ID,
# making it trivial to trace a single request across an entire system.
#
# WHEN TO USE IT:
# - Microservices architectures where a request touches multiple services
# - Async systems where logs from different operations interleave
# - Debugging production issues that span multiple components
# - Any system where you need end-to-end request visibility
#
# BEST PRACTICES:
# - Generate IDs at the system entry point (API gateway, message consumer, etc.)
# - Propagate IDs via HTTP headers (X-Correlation-ID), message metadata, etc.
# - Use thread-local or contextvars storage to avoid passing IDs everywhere
# - Include the ID in ALL log messages, not just errors
# - Keep IDs short but unique (UUID4 is common)

import uuid
import logging
import contextvars
import time
import random

# contextvars.ContextVar stores a value per-context (per-task/thread).
# This lets us access the correlation ID anywhere without passing it explicitly.
correlation_id_var: contextvars.ContextVar[str] = contextvars.ContextVar(
    "correlation_id", default="no-correlation-id"
)

# --- Custom Log Filter ---
# Injects the current correlation ID into every log record automatically.
class CorrelationIDFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.correlation_id = correlation_id_var.get()
        return True

# Set up logging to include correlation_id in every message
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(correlation_id)s] %(levelname)s %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("app")
logger.addFilter(CorrelationIDFilter())

# --- Simulated Service Functions ---
# These represent different services/layers in a distributed system.

def database_service(user_id: int) -> dict:
    """Simulates a database lookup. Logs use the correlation ID automatically."""
    logger.info(f"DB: Fetching user record for user_id={user_id}")
    time.sleep(random.uniform(0.01, 0.05))  # Simulate latency
    if user_id == 99:
        logger.warning(f"DB: User {user_id} not found — returning empty record")
        return {}
    return {"user_id": user_id, "name": f"User_{user_id}", "balance": random.randint(10, 500)}

def payment_service(user: dict, amount: float) -> bool:
    """Simulates a payment charge. Propagates the same correlation ID."""
    logger.info(f"PAYMENT: Charging user={user.get('name')} amount=${amount:.2f}")
    time.sleep(random.uniform(0.01, 0.05))
    if user.get("balance", 0) < amount:
        logger.error(f"PAYMENT: Insufficient funds for user={user.get('name')}")
        return False
    logger.info(f"PAYMENT: Charge successful for user={user.get('name')}")
    return True

def handle_request(user_id: int, amount: float) -> None:
    """
    Entry point for a single request.
    Generates a correlation ID and sets it in context before any work begins.
    All downstream calls automatically inherit this context.
    """
    # Generate a short, unique correlation ID for this request
    cid = str(uuid.uuid4())[:8]
    # Set it in the context — all code running after this line in this context sees it
    token = correlation_id_var.set(cid)

    logger.info(f"REQUEST: Handling order for user_id={user_id}, amount=${amount:.2f}")
    try:
        user = database_service(user_id)
        if not user:
            logger.error("REQUEST: Aborting — user not found")
            return
        success = payment_service(user, amount)
        status = "completed" if success else "failed"
        logger.info(f"REQUEST: Order {status}")
    finally:
        # Reset context to avoid leaking the ID into unrelated code
        correlation_id_var.reset(token)

# --- Simulate Multiple Concurrent Requests ---
# In real systems these would be separate threads/tasks; here we run sequentially
# to show how each request gets its own isolated correlation ID in logs.

if __name__ == "__main__":
    print("\n=== Simulating 4 incoming requests ===\n")
    requests = [
        (42, 75.00),   # Normal purchase
        (99, 20.
