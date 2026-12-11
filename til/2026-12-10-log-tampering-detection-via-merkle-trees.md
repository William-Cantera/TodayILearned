# TIL: Log Tampering Detection via Merkle Trees

*Date: 2026-12-10*

## Summary / Problem Statement

Logs are only useful as evidence if you can prove they haven't been modified. A compromised system where an attacker can silently edit or delete log entries renders your audit trail worthless. The challenge: how do you detect tampering **after the fact** without trusting the storage medium itself?

Merkle trees provide a cryptographically sound answer.

---

## Key Concepts & Technical Details

A **Merkle tree** is a binary tree where:
- **Leaf nodes** contain the hash of individual log entries
- **Parent nodes** contain the hash of their two children's concatenated hashes
- The **root hash** (Merkle root) is a single fingerprint representing the entire log dataset

**How tamper detection works:**

1. Each new log entry is hashed and appended as a leaf
2. Hashes propagate up, recomputing the root
3. The Merkle root is published to an **external, trusted store** (e.g., a blockchain, a separate write-once service, or a signed timestamp authority)
4. At audit time, recompute the tree from raw logs and compare roots — any mismatch signals tampering

**Efficiency advantage:**
- You don't need to re-hash the entire log to locate a corrupted entry
- A **Merkle proof** isolates the tampered leaf in `O(log n)` steps by traversing only the affected branch

**Relevant implementations:**
- **Certificate Transparency (RFC 6962)** uses append-only Merkle logs to detect rogue TLS certificates
- **Trillian** (Google) is an open-source verifiable log built on this principle
- Git's object store is structurally similar, hashing content trees recursively

---

## Practical Takeaway / Real-world Gotcha

> **Gotcha:** The Merkle root is only trustworthy if it's stored *out-of-band*. Storing the root hash alongside the logs defeats the purpose — an attacker who modifies logs can simply recompute and overwrite the root.

- Publish roots to an immutable external sink on a **fixed schedule** (e.g., every 5 minutes)
- Shorter intervals = smaller tamper window
- Consider signing roots with a hardware-backed key (HSM/TPM) to add an identity guarantee alongside integrity

Merkle trees turn log integrity from a policy promise into a **mathematical guarantee**.
