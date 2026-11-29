"""
Today I Learned Example: Optimistic vs Pessimistic Concurrency Locking
Date: 2026-11-28
"""

# Optimistic vs Pessimistic Concurrency Locking Demo
# =======================================================
# PESSIMISTIC LOCKING: Assumes conflicts WILL happen.
#   - Lock the resource BEFORE reading/writing.
#   - Use when: high contention, short transactions, data integrity is critical.
#   - Trade-off: Blocks other threads; safer but slower under heavy load.
#
# OPTIMISTIC LOCKING: Assumes conflicts are RARE.
#   - Read freely, but CHECK before writing (using a version/timestamp).
#   - Use when: low contention, read-heavy workloads, distributed systems.
#   - Trade-off: Faster normally, but must handle retry logic on conflict.

import threading
import time
import random

# ── Shared "database" record ──────────────────────────────────────────────────
record = {"value": 0, "version": 0}          # version field enables optimistic locking
pessimistic_lock = threading.Lock()           # the explicit mutex for pessimistic approach

conflict_count = 0                            # track how many optimistic conflicts occurred
conflict_lock  = threading.Lock()            # protect the counter itself

# ── PESSIMISTIC LOCKING ───────────────────────────────────────────────────────
# Best practice: always use a context manager (with) so the lock is released
# even if an exception occurs inside the critical section.

def pessimistic_update(thread_id: int, shared: dict) -> None:
    """Acquire lock first, then read-modify-write. No conflicts possible."""
    with pessimistic_lock:                    # blocks until lock is available
        old = shared["value"]
        time.sleep(random.uniform(0.001, 0.005))   # simulate DB round-trip
        shared["value"] = old + 1
        print(f"  [Pessimistic] Thread-{thread_id}: {old} → {shared['value']}")

# ── OPTIMISTIC LOCKING ────────────────────────────────────────────────────────
# Best practice: wrap the CAS (Compare-And-Swap) step in a loop so the
# operation retries automatically when a conflict is detected.

def optimistic_update(thread_id: int, shared: dict) -> None:
    """Read freely; only lock briefly during the final commit (CAS pattern)."""
    global conflict_count
    while True:
        # 1. Snapshot the current state WITHOUT holding any lock
        snapshot_value   = shared["value"]
        snapshot_version = shared["version"]

        time.sleep(random.uniform(0.001, 0.005))   # simulate work / computation

        # 2. Commit phase: lock ONLY long enough to check version + write
        with pessimistic_lock:                # reuse same lock just for the swap
            if shared["version"] == snapshot_version:   # no one else changed it
                shared["value"]   = snapshot_value + 1
                shared["version"] += 1
                print(f"  [Optimistic]  Thread-{thread_id}: "
                      f"{snapshot_value} → {shared['value']} (v{shared['version']})")
                break                         # success – exit retry loop
            else:
                # Conflict detected: another thread changed the record; retry
                with conflict_lock:
                    conflict_count += 1
                print(f"  [Optimistic]  Thread-{thread_id}: CONFLICT – retrying…")

# ── Runner helper ─────────────────────────────────────────────────────────────

def run_demo(label: str, target_fn, shared: dict, n_threads: int = 5) -> None:
    shared.update({"value": 0, "version": 0})     # reset before each demo
    print(f"\n{'='*55}\n{label}\n{'='*55}")
    threads = [threading.Thread(target=target_fn, args=(i, shared))
               for i in range(n_threads)]
    start = time.perf_counter()
    for t in threads: t.start()
    for t in threads: t.join()
    elapsed = time.perf_counter() - start
    print(f"  Final value : {shared['value']} (expected {n_threads})")
    print(f"  Time elapsed: {elapsed:.4f}s")

# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    N = 8   # number of concurrent threads

    run_demo("PESSIMISTIC LOCKING", pessimistic_update, record, N)

    print(f"\n  Optimistic conflicts before run: {conflict_count}")
    run_demo("OPTIMISTIC LOCKING",  optimistic_update,  record, N)
    print(f"  Total optimistic conflicts detected: {conflict_count}")

    print("\n── Key Takeaways ─
