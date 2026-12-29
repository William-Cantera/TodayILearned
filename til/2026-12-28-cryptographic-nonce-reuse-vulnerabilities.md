# TIL: Cryptographic Nonce Reuse Vulnerabilities

*Date: 2026-12-28*

## Summary / Problem Statement

Reusing a cryptographic nonce (number used once) with the same key in certain encryption schemes completely breaks confidentiality — and sometimes integrity — of the ciphertext. This is a surprisingly easy mistake to make and has caused real-world vulnerabilities in production systems.

---

## Key Concepts & Technical Details

**What is a nonce?**
- A nonce is a value that must be unique per encryption operation under a given key.
- It doesn't need to be secret, but it *must never repeat*.

**Why reuse is catastrophic (stream cipher / CTR mode example):**
- In CTR mode or any stream cipher, the keystream is generated from `Key + Nonce`.
- If you encrypt two plaintexts with the same `Key + Nonce`:
  - `C1 = P1 XOR Keystream`
  - `C2 = P2 XOR Keystream`
  - An attacker computes `C1 XOR C2 = P1 XOR P2`
- With two XOR'd plaintexts, known-plaintext attacks or frequency analysis can recover both messages entirely.

**AES-GCM is especially sensitive:**
- AES-GCM provides both encryption *and* authentication (AEAD).
- Nonce reuse doesn't just leak plaintext — it **destroys the authentication tag**, allowing an attacker to **forge ciphertext** undetected.
- This is sometimes called the "GCM nonce misuse" problem and is well-documented in CVEs affecting TLS implementations.

**Common causes of accidental reuse:**
- Using a counter that resets on service restart.
- Generating nonces with insufficient entropy (e.g., 32-bit random values at scale).
- Copying encryption code without understanding nonce lifecycle.

---

## Practical Takeaway / Real-world Gotcha

- **Use random 96-bit (12-byte) nonces for AES-GCM** — collision probability stays negligible up to ~2³² messages per key.
- **Rotate keys frequently** to bound the nonce space in use.
- **Prefer misuse-resistant schemes** like AES-GCM-SIV or XChaCha20-Poly1305, which are designed to tolerate nonce reuse better.
- Never derive nonces from predictable state (timestamps, counters) without a robust uniqueness guarantee.

> **Rule of thumb:** If your encryption function accepts a nonce you supply manually, treat that parameter with the same care as the key itself.
