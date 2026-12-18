# TIL: DNS Exfiltration and Tunneling Detection

*Date: 2026-12-17*

## Summary / Problem Statement

DNS is rarely blocked at the perimeter, making it an attractive covert channel for attackers. DNS exfiltration encodes stolen data inside query strings, while DNS tunneling establishes a full bidirectional communication channel — often used to bypass firewalls, exfiltrate data, or maintain C2 (command-and-control) persistence.

---

## Key Concepts & Technical Details

**How it works:**
- Attackers encode data (Base32/Base64) into subdomain labels: `aGVsbG8=.attacker-c2.com`
- A malicious authoritative DNS server decodes and reassembles the payload
- Tools like `iodine`, `dnscat2`, and `dns2tcp` automate full tunnel setup over DNS

**Detection signals to monitor:**
- **High query volume** from a single host to a single domain
- **Unusually long subdomain labels** (legitimate FQDNs rarely exceed 30–40 chars per label)
- **High entropy subdomains** — Base64/hex-encoded strings score high on Shannon entropy
- **Rare or newly registered domains** acting as resolvers
- **Low TTL values** combined with high query frequency
- **Non-standard record types** (TXT, NULL, CNAME) used in rapid succession

**Key metrics to baseline:**
```
Avg subdomain label length  > 40 chars  → suspicious
Unique subdomains per domain > 100/hour → suspicious
Shannon entropy of label     > 3.5 bits → suspicious
```

**Detection tooling:**
- **Zeek (Bro)** — `dns.log` provides rich per-query metadata
- **BIND query logging** + SIEM correlation rules
- **Passive DNS platforms** (Farsight DNSDB, VirusTotal) for domain reputation
- **ML-based anomaly detection** on query frequency and entropy distributions

---

## Practical Takeaway / Real-world Gotcha

> **Gotcha:** Legitimate services like CDNs, telemetry agents, and cloud SDKs generate high-volume, long-label DNS queries too — naive rules will flood you with false positives.

**What actually works:**
- Whitelist known-good high-volume resolvers *before* alerting
- Combine entropy scoring **with** domain age and query rate — no single signal is sufficient
- Alert on *sustained* anomalies over a rolling window (e.g., 15-minute buckets), not individual queries
- Treat internal resolvers as a chokepoint — route all DNS through a logging-capable resolver rather than allowing direct external resolution from endpoints
