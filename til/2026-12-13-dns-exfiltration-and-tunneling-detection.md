# TIL: DNS Exfiltration and Tunneling Detection

*Date: 2026-12-13*

## Summary / Problem Statement

DNS is rarely blocked at the perimeter, making it an attractive covert channel for attackers. DNS exfiltration encodes stolen data inside query hostnames, while DNS tunneling establishes a full bidirectional communication channel — often used to bypass firewalls, maintain C2 access, or slowly leak sensitive data without triggering traditional alerts.

---

## Key Concepts & Technical Details

**How it works:**
- Attackers encode data (Base32/Base64) into subdomain labels: `aGVsbG8K.attacker-controlled.com`
- A malicious authoritative DNS server decodes the queries and responds with encoded payloads in `TXT`, `CNAME`, or `A` records
- Tools like **Iodine**, **DNScat2**, and **dns2tcp** automate full tunnel setup over port 53

**Detection signals to monitor:**
- **High query volume** to a single domain — legitimate domains rarely see hundreds of queries per minute from one host
- **Unusually long subdomain labels** — RFC 1035 allows up to 63 chars per label; legitimate traffic rarely approaches this
- **High entropy subdomains** — Base64/Base32 strings have measurably higher Shannon entropy than real hostnames
- **Rare or newly registered domains** — check domain age via WHOIS or threat intel feeds
- **Excessive `TXT` record lookups** — uncommon in normal user traffic
- **Low TTL values** — tunneling tools often use TTL=0 to prevent caching

**Useful detection queries (conceptual):**
```
# Flag queries with subdomain length > 50 chars
# Flag domains with avg subdomain entropy > 3.5 bits/char
# Alert on > 200 unique subdomains queried per domain per hour
```

---

## Practical Takeaway / Real-world Gotcha

> **Gotcha:** Blocking all long DNS queries will break legitimate services. CDNs, Let's Encrypt ACME challenges, and some SaaS platforms generate high-entropy or long subdomains legitimately.

- **Baseline first** — establish normal DNS query patterns per host before alerting
- **Combine signals** — entropy + volume + domain age together yield far fewer false positives than any single metric
- **Log at the resolver** — endpoint DNS logs (e.g., via Sysmon Event ID 22 or EDR) catch tunneling that bypasses network taps
- Consider deploying **passive DNS analytics** (Zeek, Elastic, or Splunk DNS dashboards) to make anomaly hunting scalable
