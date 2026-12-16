# TIL: Linux Capabilities and Privilege Escalation

*Date: 2026-12-15*

## Summary / Problem Statement

Running processes as `root` to access privileged operations is a blunt instrument. Linux capabilities let you grant **fine-grained privileges** to binaries or processes — but misconfigured capabilities are a classic privilege escalation vector that's easy to overlook.

---

## Key Concepts & Technical Details

Linux splits the traditional all-or-nothing root privilege into **~40 discrete capabilities**, each controlling a specific class of operations.

**Common capabilities:**

| Capability | What it allows |
|---|---|
| `CAP_NET_BIND_SERVICE` | Bind to ports below 1024 |
| `CAP_SYS_PTRACE` | Trace arbitrary processes |
| `CAP_SETUID` | Arbitrarily change process UIDs |
| `CAP_DAC_READ_SEARCH` | Bypass file read permission checks |

**How capabilities are set on files:**

```bash
# Grant a binary the ability to bind low ports without root
sudo setcap cap_net_bind_service=ep /usr/bin/node

# Inspect capabilities on a file
getcap /usr/bin/node

# Find ALL binaries with capabilities set (pentest goldmine)
getcap -r / 2>/dev/null
```

**The privilege escalation risk:**

- `CAP_SETUID` on a binary like `python3` means any user can call `os.setuid(0)` and become root.
- `CAP_DAC_READ_SEARCH` on a utility lets an attacker read `/etc/shadow` directly.
- These don't show up in a standard `find / -perm -4000` SUID search — they're invisible unless you specifically check capabilities.

---

## Practical Takeaway / Real-world Gotcha

> **Capabilities are inherited by child processes and scripts**, not just the binary itself. Setting `cap_setuid+ep` on `python3` means *every Python script* run by that interpreter can escalate.

**Hardening checklist:**

- Audit your system regularly: `getcap -r / 2>/dev/null`
- Prefer `=p` (permitted only) over `=ep` (effective + permitted) where possible
- Use **ambient capabilities** carefully in containerized workloads — they persist across `exec` calls
- In Docker/Kubernetes, explicitly `drop: ALL` capabilities and add back only what's needed

Capabilities feel like a security improvement over SUID — and they are — but a single misconfigured binary can silently hand an attacker the keys.
