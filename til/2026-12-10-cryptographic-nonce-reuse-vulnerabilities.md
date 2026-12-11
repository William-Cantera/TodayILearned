# TIL: Cryptographic Nonce Reuse Vulnerabilities

*Date: 2026-12-10*

## Summary / Problem Statement

Reusing a cryptographic nonce ("number used once") with the same key can completely break the confidentiality — and sometimes integrity — of an encryption scheme. This is one of those subtle mistakes that looks harmless in code but is catastrophic in practice.

---

## Key Concepts & Technical Details

**What is a nonce?**
- A nonce is a value that must be unique per encryption operation under a given key.
- It doesn't need to be secret, but it *must never repeat* for the same key.

**Why reuse is fatal — the two-time pad attack:**
- Stream ciphers (and CTR/GCM modes) generate a keystream: `ciphertext = plaintext XOR keystream`.
- If two messages are encrypted with the same key + nonce, they share the **same keystream**.
- An attacker who captures both ciphertexts can XOR them together:
  ```
  C1 XOR C2 = (P1 XOR KS) XOR (P2 XOR KS) = P1 XOR P2
  ```
- With `P1 XOR P2`, known-plaintext or crib-dragging techniques can recover both plaintexts.

**AES-GCM is especially sensitive:**
- Nonce reuse in GCM doesn't just leak plaintext — it **exposes the authentication key (H)**.
- Once H is known, an attacker can forge authentication tags for arbitrary messages.
- This upgrades the attack from confidentiality breach to full **integrity compromise**.

**Common causes of nonce reuse:**
- Stateless services generating nonces from low-entropy sources (e.g., timestamps with low resolution).
- Backup restoration rolling back a counter to a previously used state.
- Multi-instance deployments sharing the same key without coordinating nonce spaces.

---

## Practical Takeaway / Real-world Gotcha

> **Never manage nonces manually if you can avoid it.**

- Prefer **AES-GCM-SIV** or **ChaCha20-Poly1305** in contexts where nonce misuse resistance matters — these schemes degrade more gracefully under reuse.
- When you *must* use standard AES-GCM, generate nonces with a **CSPRNG** (96-bit random nonces give negligible collision probability under ~2³² messages per key).
- **Rotate keys frequently** and treat key + nonce as an inseparable pair in your threat model.
