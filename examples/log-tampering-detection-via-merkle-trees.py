"""
Today I Learned Example: Log Tampering Detection via Merkle Trees
Date: 2026-12-30
"""

# Log Tampering Detection via Merkle Trees
#
# WHAT: A Merkle tree is a binary hash tree where each leaf node contains the hash
# of a data block, and each parent node contains the hash of its children's hashes.
# The root hash (Merkle root) acts as a cryptographic fingerprint of all data.
#
# WHY USE IT: In logging systems, any tampering with a single log entry changes its
# hash, which propagates up the tree, changing the root hash. This makes it
# computationally infeasible to modify logs without detection.
#
# WHEN TO USE:
#   - Audit logs that must be tamper-evident (financial, security, compliance)
#   - Distributed systems where logs are replicated across nodes
#   - Any scenario requiring cryptographic proof of log integrity
#
# BEST PRACTICES:
#   - Store the Merkle root separately from the logs (different server/HSM)
#   - Use SHA-256 or stronger hashing algorithms
#   - Periodically snapshot and store roots to limit tampering windows
#   - Include timestamps in log entries to prevent reordering attacks

import hashlib
from typing import List, Optional


def hash_data(data: str) -> str:
    """Compute SHA-256 hash of a string, returning hex digest."""
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def build_merkle_tree(leaves: List[str]) -> List[List[str]]:
    """
    Build a Merkle tree from a list of leaf hashes.
    Returns all levels of the tree, from leaves (level 0) to root (last level).
    If the number of nodes at a level is odd, the last node is duplicated
    (standard Merkle tree convention to maintain a complete binary tree).
    """
    if not leaves:
        return []

    tree = [leaves[:]]  # Level 0: leaf hashes
    current_level = leaves[:]

    while len(current_level) > 1:
        next_level = []
        # Duplicate last node if odd number of nodes at this level
        if len(current_level) % 2 == 1:
            current_level.append(current_level[-1])

        for i in range(0, len(current_level), 2):
            # Parent hash = hash(left_child + right_child)
            combined = current_level[i] + current_level[i + 1]
            next_level.append(hash_data(combined))

        tree.append(next_level)
        current_level = next_level

    return tree


def get_merkle_root(log_entries: List[str]) -> Optional[str]:
    """Compute the Merkle root for a list of log entry strings."""
    if not log_entries:
        return None
    leaf_hashes = [hash_data(entry) for entry in log_entries]
    tree = build_merkle_tree(leaf_hashes)
    return tree[-1][0]  # Root is the single node at the top level


def verify_log_integrity(original_root: str, current_entries: List[str]) -> bool:
    """
    Verify log integrity by recomputing the Merkle root and comparing to stored root.
    Returns True if logs are intact, False if tampering is detected.
    """
    current_root = get_merkle_root(current_entries)
    return current_root == original_root


# ── Demo ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Simulate a sequence of immutable log entries
    logs = [
        "2024-01-10T08:00:01 INFO  User alice logged in",
        "2024-01-10T08:05:22 INFO  User alice accessed /reports",
        "2024-01-10T08:10:45 WARN  Failed login attempt for user bob",
        "2024-01-10T08:15:03 INFO  User alice logged out",
    ]

    # Compute and store the trusted Merkle root (store this separately!)
    trusted_root = get_merkle_root(logs)
    print(f"[SETUP]  Trusted Merkle root: {trusted_root}\n")

    # Scenario 1: Verify unmodified logs — should pass
    print("[TEST 1] Verifying unmodified logs...")
    result = verify_log_integrity(trusted_root, logs)
    print(f"         Integrity check passed: {result}\n")  # Expected: True

    # Scenario 2: Attacker modifies a single log entry
    tampered_logs = logs[:]
    tampered_logs[2] = "2024-01-10T08:10:45 INFO  User bob logged in successfully"
    tampered_root = get_merkle_root(tampered_logs)
    print("[TEST 2] Verifying tampered logs (
