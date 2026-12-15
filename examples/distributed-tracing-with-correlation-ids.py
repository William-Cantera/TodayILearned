"""
Today I Learned Example: Distributed Tracing with Correlation IDs
Date: 2026-12-14
"""

# Distributed Tracing with Correlation IDs
# ==============================================
# This pattern assigns a unique ID to each request/operation that flows through
# multiple services or components. Every log message includes this ID, making it
# possible to trace the full journey of a request across distributed systems.
#
# WHEN TO USE:
#   - Microservices architectures where requests span multiple services
#   - Async workflows where operations are processed in separate threads/processes
#   - Debugging production issues by filtering logs for a specific request
#   - Auditing and compliance tracking
#
# BEST PRACTICES:
#   - Generate IDs at the entry point (API gateway, first service)
#   - Propagate IDs via headers (HTTP: X-Correlation-ID), message metadata, etc.
#   - Use thread-local or context-variable storage to avoid passing IDs explicitly
#   - Include parent/child span relationships for nested operations
#   - Never reuse IDs; prefer UUID4 for global uniqueness

import uuid
import logging
import threading
from contextvars import ContextVar
from datetime import datetime

# ContextVar stores the correlation ID per async task or thread context.
# Unlike threading.local, ContextVar works correctly with asyncio too.
correlation_id: ContextVar[str] = ContextVar("correlation_id", default="NO-CORRELATION-ID")

# --- Custom Log Filter ---
# Injects the current correlation ID into every log record automatically,
# so callers never need to include it manually in each log call.
class CorrelationIDFilter(logging.Filter):
    def filter(self, record):
        record.correlation_id = correlation_id.get()
        return True

# --- Logger Setup ---
handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter(
    "%(asctime)s [%(correlation_id)s] %(levelname)s %(name)s - %(message)s",
    datefmt="%H:%M:%S"
))
handler.addFilter(CorrelationIDFilter())

logger = logging.getLogger("app")
logger.setLevel(logging.DEBUG)
logger.addHandler(handler)

# --- Simulated Service Functions ---
def payment_service(amount: float):
    """Simulates a downstream payment microservice."""
    logger.info(f"Processing payment of ${amount:.2f}")
    logger.debug("Validating payment credentials...")
    logger.info("Payment authorized successfully")

def inventory_service(item: str, qty: int):
    """Simulates a downstream inventory microservice."""
    logger.info(f"Reserving {qty}x '{item}' in inventory")
    logger.debug("Checking warehouse stock levels...")
    logger.warning(f"Low stock alert: only 3 units of '{item}' remaining")

def notification_service(user: str):
    """Simulates sending a confirmation notification."""
    logger.info(f"Sending order confirmation to user '{user}'")

def handle_order(user: str, item: str, qty: int, amount: float):
    """
    Entry point for an order request. A new correlation ID is generated here
    and set in the context — all downstream calls automatically inherit it.
    """
    request_id = str(uuid.uuid4())          # Generate unique ID for this request
    token = correlation_id.set(request_id)  # Bind ID to current execution context

    logger.info(f"=== New order received for user '{user}' ===")
    try:
        payment_service(amount)
        inventory_service(item, qty)
        notification_service(user)
        logger.info("=== Order completed successfully ===")
    finally:
        correlation_id.reset(token)         # Restore previous context (clean up)

# --- Demonstrate Concurrent Requests ---
# Each thread gets its own correlation ID; logs from different requests
# are clearly distinguishable even when interleaved.
if __name__ == "__main__":
    orders = [
        ("alice", "Laptop",     1, 999.99),
        ("bob",   "Headphones", 2, 149.50),
        ("carol", "Keyboard",   1,  79.00),
    ]

    threads = [
        threading.Thread(target=handle_order, args=order, name=f"order-{i}")
        for i, order in enumerate(orders)
    ]

    print("--- Simulating 3 concurrent order requests ---\n")
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print("\n--- All orders processed. Filter logs by correlation ID to trace each request. ---")
