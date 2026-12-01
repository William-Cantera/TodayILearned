# TIL: Linux Capabilities and Privilege Escalation

*Date: 2026-11-30*

## Summary / Problem Statement

While auditing a containerized service, I discovered a binary with `cap_net_bind_service` set — which led me down a rabbit hole of Linux capabilities and how they can silently introduce privilege escalation vectors if misconfigured.

---

## Key Concepts & Technical Details

Traditional Unix security is binary: a process either runs as root (full privileges) or as a regular user (restricted). **Linux Capabilities** break root's power into discrete, granular units that can be granted independently.

**Common capabilities to know:**

- `CAP_NET_BIND_SERVICE` — Bind to ports below 1024 without root
- `CAP_SYS_PTRACE` — Trace arbitrary processes (dangerous in containers)
- `CAP_DAC_OVERRIDE` — Bypass file read/write/execute permission checks
- `CAP_SETUID` — Manipulate process UIDs (classic escalation vector)
- `CAP_SYS_ADMIN` — The "god mode" capability; covers a huge attack surface

**Capability sets on a file:**

```bash
# View capabilities on a binary
getcap /usr/bin/python3

# Set a capability (requires root)
setcap cap_net_bind_service+ep /usr/bin/python3

# Find ALL binaries with capabilities set (audit command)
getcap -r / 2>/dev/null
```

**The three file capability sets:**

| Set | Meaning |
|---|---|
| `e` (Effective) | Active at runtime |
| `p` (Permitted) | Can be activated |
| `i` (Inheritable) | Passed to child processes |

**Escalation scenario:** A binary with `cap_setuid+ep` can call `setuid(0)` and spawn a root shell — no SUID bit required, and many security scanners miss this.

---

## Practical Takeaway / Real-world Gotcha

> **Capabilities are invisible to standard `ls -la` permission checks.**

A file can look completely normal (`-rwxr-xr-x`) yet carry a capability that grants near-root power. This makes them easy to overlook in security reviews.

**Defensive checklist:**

- Run `getcap -r / 2>/dev/null` regularly in audits and CI pipelines
- In Docker, avoid `--cap-add=SYS_ADMIN`; prefer the minimal capability needed
- Use `capsh --print` inside containers to verify the effective capability set
- Treat any binary with `CAP_SETUID` or `CAP_DAC_OVERRIDE` as a critical finding
