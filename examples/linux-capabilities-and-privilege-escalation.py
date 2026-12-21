"""
Today I Learned Example: Linux Capabilities and Privilege Escalation
Date: 2026-12-20
"""

#!/usr/bin/env python3
# Linux Capabilities and Privilege Escalation
# ============================================
# Linux capabilities divide root privileges into distinct units.
# Instead of running a process as full root, you can grant specific
# capabilities (e.g., CAP_NET_BIND_SERVICE to bind ports < 1024).
# This reduces attack surface compared to full SUID or sudo access.
#
# BEST PRACTICES:
# - Grant only the minimum capabilities needed (principle of least privilege)
# - Audit capabilities regularly: getcap -r / 2>/dev/null
# - Prefer capabilities over SUID binaries
# - Never grant CAP_SYS_ADMIN or CAP_ALL without strong justification
# - Use namespaces + capabilities for container isolation

import os
import sys
import stat
import subprocess
import ctypes
import ctypes.util

# --- Capability constants (from linux/capability.h) ---
CAP_CHOWN          = 0   # Change file ownership
CAP_DAC_OVERRIDE   = 1   # Bypass file read/write/execute permission checks
CAP_NET_BIND_SERVICE = 10  # Bind to ports below 1024
CAP_NET_RAW        = 13  # Use RAW and PACKET sockets
CAP_SYS_ADMIN      = 21  # Wide range of admin operations (dangerous!)
CAP_SETUID         = 7   # Make arbitrary changes to process UIDs
CAP_SETGID         = 6   # Make arbitrary changes to process GIDs

CAP_NAMES = {
    0: "CAP_CHOWN", 1: "CAP_DAC_OVERRIDE", 6: "CAP_SETGID",
    7: "CAP_SETUID", 10: "CAP_NET_BIND_SERVICE", 13: "CAP_NET_RAW",
    21: "CAP_SYS_ADMIN",
}

def check_current_user():
    """Show real vs effective UID — key to understanding privilege escalation."""
    real_uid  = os.getuid()
    eff_uid   = os.geteuid()
    real_gid  = os.getgid()
    eff_gid   = os.getegid()
    print(f"[*] Real UID={real_uid}, Effective UID={eff_uid}")
    print(f"[*] Real GID={real_gid}, Effective GID={eff_gid}")
    if eff_uid == 0:
        print("[!] Running as root (effective) — full privileges active")
    elif real_uid != eff_uid:
        print("[!] SUID detected: real != effective UID — potential escalation vector")

def read_proc_capabilities():
    """
    /proc/self/status contains CapPrm (permitted) and CapEff (effective)
    capability bitmasks. Decoding these reveals what a process can do.
    Attack scenario: a misconfigured service with CAP_SETUID can escalate to root.
    """
    print("\n[*] Reading capabilities from /proc/self/status:")
    try:
        with open("/proc/self/status") as f:
            for line in f:
                if line.startswith(("CapInh", "CapPrm", "CapEff", "CapBnd", "CapAmb")):
                    name, hex_val = line.strip().split(":\t")
                    bitmask = int(hex_val, 16)
                    active = [CAP_NAMES[b] for b in CAP_NAMES if bitmask & (1 << b)]
                    print(f"  {name}: {hex_val}  -> {active if active else '(none recognized)'}")
    except FileNotFoundError:
        print("  /proc not available (not Linux?)")

def find_files_with_capabilities():
    """
    Enumerate files with capabilities set — a common privilege escalation path.
    Example: python3 with cap_setuid+ep can call os.setuid(0) to become root.
    Run manually: getcap -r / 2>/dev/null
    """
    print("\n[*] Searching for binaries with capabilities (requires 'getcap'):")
    try:
        result = subprocess.run(
            ["getcap", "-r", "/usr/bin", "/usr/sbin", "/bin", "/sbin"],
            capture_output=True, text=True, timeout=10
        )
        output = result.stdout.strip()
        print(output if output else "  No capabilities found in common dirs")
        if "cap_setuid" in output or "cap_sys_admin" in output:
            print("[!] DANGEROUS: cap_setuid or cap_sys_admin found — escalation possible!")
    except (FileNotFoundError, subprocess.TimeoutExpired):
        print("
