# TIL: DNS Exfiltration and Tunneling Detection

*Date: 2026-12-10*

## Summary / Problem Statement

DNS is often overlooked as an exfiltration channel because most firewalls allow outbound port 53 traffic without inspection. Attackers exploit this by encoding stolen data or tunneling full command-and-control (C2) traffic inside DNS queries and responses — bypassing traditional perimeter controls entirely.

## Key Concepts & Technical Details

**How DNS Tunneling Works:**
- Data is Base32/Base64-encoded and embedded in subdomain labels (e.g., `aGVsbG8=.attacker.com`)
- The attacker controls the authoritative DNS server, decoding queries and responding with encoded payloads
- Tools like **Iodine**, **DNScat2**, and **Cobalt Strike** make this trivially easy to set up

**Detection Signals to Monitor:**
- **High query volume** to a single domain — legitimate domains rarely see hundreds of queries per minute from one host
- **Unusually long subdomain labels** — RFC 1035 allows up to 63 chars per label; legitimate traffic rarely uses more than ~20
- **High entropy subdomains** — Base64/hex-encoded strings score significantly higher on Shannon entropy than real hostnames
- **Rare or newly registered domains** — check domain age via WHOIS; tunneling infrastructure is often spun up fresh
- **Non-standard record types** — abuse of `TXT`, `NULL`, `CNAME`, or `MX` records for data transfer
- **Low TTL values** — attackers set TTLs near zero to avoid caching and enable real-time C2

**Useful Detection Queries (conceptual):**
```sql
-- Flag hosts with >200 unique DNS queries in 5 minutes
SELECT src_ip, COUNT(DISTINCT query) AS query_count
FROM dns_logs
WHERE timestamp > NOW() - INTERVAL 5 MINUTE
GROUP BY src_ip
HAVING query_count > 200;
```

## Practical Takeaway / Real-world Gotcha

> DNS exfiltration can operate **entirely within allowed firewall rules** — no exotic ports needed.

- Enable **DNS logging** at the resolver level (e.g., BIND query logs, Windows DNS debug logs, or a dedicated DNS security tool like Cisco Umbrella)
- Don't rely solely on volume thresholds — a slow-and-low exfil campaign deliberately stays under rate limits; **entropy analysis catches what volume misses**
- Consider blocking recursive resolution to external resolvers and forcing all traffic through an inspecting internal resolver
