"""
Today I Learned Example: Distributed Tracing with Correlation IDs
Date: 2026-12-05
"""

# Distributed Tracing with Correlation IDs
# =============================================
# This pattern assigns a unique ID to each request/operation that flows through
# multiple services or components. Every log message includes this ID, making it
# trivial to trace a single request across an entire distributed system.
#
# WHEN TO USE:
#   - Microservices architectures where requests span multiple services
#   - Async task pipelines where work is handed off between workers
#   - Debugging production issues by filtering logs for one correlation ID
#
# BEST PRACTICES:
#   - Generate IDs at the entry point (API gateway, first service)
#   - Propagate the ID in HTTP headers (e.g., X-Correlation-ID)
#   - Use context variables so the ID is thread/async-safe
#   - Never reuse IDs; UUIDs or similar entropy sources work well

import uuid
import logging
import time
from contextvars import ContextVar
from functools import wraps

# ContextVar stores the correlation ID per-thread or per-async-task,
# preventing ID leakage between concurrent requests.
correlation_id: ContextVar[str] = ContextVar("correlation_id", default="NO-ID")

# --- Custom log formatter that automatically injects the correlation ID ---
class CorrelationFormatter(logging.Formatter):
    def format(self, record):
        # Pull the current correlation ID from context and attach it to the record
        record.correlation_id = correlation_id.get()
        return super().format(record)

def setup_logging():
    handler = logging.StreamHandler()
    handler.setFormatter(CorrelationFormatter(
        fmt="%(asctime)s [%(correlation_id)s] %(levelname)s %(name)s: %(message)s",
        datefmt="%H:%M:%S"
    ))
    logging.basicConfig(level=logging.INFO, handlers=[handler])

# --- Decorator: wraps a function in a new or inherited correlation context ---
def traced(func=None, *, new_trace=False):
    """
    If new_trace=True, generates a fresh correlation ID (entry point).
    Otherwise, inherits the existing ID (internal service calls).
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if new_trace or correlation_id.get() == "NO-ID":
                cid = str(uuid.uuid4())[:8]   # Short ID for readability
            else:
                cid = correlation_id.get()    # Propagate existing trace
            token = correlation_id.set(cid)   # Set in current context
            try:
                return fn(*args, **kwargs)
            finally:
                correlation_id.reset(token)   # Restore previous context safely
        return wrapper
    return decorator(func) if func else decorator

# --- Simulated service functions ---
logger = logging.getLogger("services")

@traced(new_trace=True)          # Entry point: always creates a fresh trace ID
def handle_request(user_id: int):
    logger.info(f"Received request for user_id={user_id}")
    user = fetch_user(user_id)
    result = process_order(user)
    logger.info(f"Request complete, result={result}")
    return result

@traced                          # Internal call: inherits the trace ID
def fetch_user(user_id: int):
    logger.info(f"Fetching user record from database, user_id={user_id}")
    time.sleep(0.01)             # Simulate I/O
    return {"id": user_id, "name": "Alice"}

@traced                          # Internal call: inherits the trace ID
def process_order(user: dict):
    logger.info(f"Processing order for {user['name']}")
    time.sleep(0.01)
    return "ORDER-CONFIRMED"

# --- Main: simulate two concurrent requests to show ID isolation ---
if __name__ == "__main__":
    setup_logging()

    print("\n=== Simulating two separate requests ===\n")

    # Each call to handle_request generates its own unique correlation ID.
    # All nested calls (fetch_user, process_order) share that same ID,
    # so you can grep logs for one ID and see the full request lifecycle.
    handle_request(user_id=42)
    print()
    handle_request(user_id=99)

    print("\n=== Threading demo: IDs stay isolated per thread ===\n")
    import threading
    threads = [threading.Thread(target=handle_request, args=(i,)) for i in range(3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
