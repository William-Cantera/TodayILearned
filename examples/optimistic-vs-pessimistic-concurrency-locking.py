"""
Today I Learned Example: Optimistic vs Pessimistic Concurrency Locking
Date: 2026-12-30
"""

# Optimistic vs Pessimistic Concurrency Locking Demo
# =======================================================
# Concurrency control ensures data integrity when multiple threads
# access shared resources simultaneously.
#
# PESSIMISTIC LOCKING: Assumes conflicts WILL happen.
#   - Locks the resource before reading/writing.
#   - Other threads must WAIT until the lock is released.
#   - Best for: High-contention environments, short transactions.
#   - Risk: Deadlocks, reduced throughput under heavy load.
#
# OPTIMISTIC LOCKING: Assumes conflicts are RARE.
#   - No lock on read; uses a version/timestamp to detect conflicts.
#   - On write: check if version changed since last read.
#   - If changed -> conflict detected -> retry or abort.
#   - Best for: Low-contention environments, read-heavy workloads.
#   - Risk: Wasted work on retries if contention is actually high.

import threading
import time
import random

# ── Shared "database" record ──────────────────────────────────────────────────
record = {"balance": 100, "version": 0}
record_lock = threading.Lock()          # Used only by pessimistic approach

# ── PESSIMISTIC LOCKING ───────────────────────────────────────────────────────
# Acquire the lock BEFORE reading, hold it through the write, then release.
# Guarantees no other thread can interfere during the entire read-modify-write.

def pessimistic_deposit(thread_id, amount):
    with record_lock:                   # Block until lock is acquired
        balance = record["balance"]     # Safe read (lock held)
        time.sleep(0.01)                # Simulate processing time
        record["balance"] = balance + amount
        record["version"] += 1
        print(f"[Pessimistic] Thread-{thread_id}: "
              f"deposited {amount:+d} → balance={record['balance']}")

# ── OPTIMISTIC LOCKING ────────────────────────────────────────────────────────
# Read WITHOUT a lock. Record the version. Before writing, re-check the version.
# If version changed, another thread modified the data → retry the operation.

def optimistic_deposit(thread_id, amount, max_retries=5):
    for attempt in range(1, max_retries + 1):
        # --- Read phase (no lock) ---
        snapshot_version = record["version"]
        balance = record["balance"]
        time.sleep(0.01)                # Simulate processing time

        # --- Validate & Write phase (short critical section) ---
        with record_lock:               # Lock only for the compare-and-swap
            if record["version"] != snapshot_version:
                # Conflict! Another thread changed the data → retry
                print(f"[Optimistic]  Thread-{thread_id}: "
                      f"conflict on attempt {attempt}, retrying…")
                time.sleep(random.uniform(0, 0.005))  # Back-off before retry
                continue
            # Version matches → safe to commit
            record["balance"] = balance + amount
            record["version"] += 1
            print(f"[Optimistic]  Thread-{thread_id}: "
                  f"deposited {amount:+d} → balance={record['balance']}")
            return  # Success
    print(f"[Optimistic]  Thread-{thread_id}: FAILED after {max_retries} retries")

# ── Run Pessimistic Demo ──────────────────────────────────────────────────────
print("=" * 60)
print("PESSIMISTIC LOCKING — 4 threads depositing concurrently")
print("=" * 60)
record.update({"balance": 100, "version": 0})
threads = [threading.Thread(target=pessimistic_deposit, args=(i, 10))
           for i in range(1, 5)]
for t in threads: t.start()
for t in threads: t.join()
print(f"Final balance (expected 140): {record['balance']}\n")

# ── Run Optimistic Demo ───────────────────────────────────────────────────────
print("=" * 60)
print("OPTIMISTIC LOCKING  — 4 threads depositing concurrently")
print("=" * 60)
record.update({"balance": 100, "version": 0})
threads = [threading.Thread(target=optimistic_deposit, args=(i, 10))
           for i in range(1, 5)]
for t in threads: t.start()
for t in threads: t.join()
print(f"Final balance (expected 140): {record['balance']}")

# ── Key Takeaways ─────────────────────────────────────────────────────────────
# 1. Both approaches reach the correct final balance (140).
# 2. Pessimistic
