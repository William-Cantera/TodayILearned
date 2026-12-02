"""
Today I Learned Example: Linux Capabilities and Privilege Escalation
Date: 2026-12-01
"""

#!/usr/bin/env python3
# Linux Capabilities and Privilege Escalation
# ============================================
# Linux capabilities divide root privileges into distinct units that can be
# independently assigned to processes/files. This is safer than full root
# access (principle of least privilege). However, misconfigured capabilities
# are a common privilege escalation vector in CTFs and real-world systems.
#
# Common dangerous capabilities:
#   cap_setuid    - Can change UID to 0 (root) -> full privilege escalation
#   cap_net_raw   - Raw socket access -> network sniffing/spoofing
#   cap_sys_admin - Broad admin ops -> near-root equivalent
#   cap_dac_override - Bypass file permission checks -> read any file
#   cap_sys_ptrace - Trace any process -> memory inspection/injection

import os
import stat
import subprocess
import sys
import struct

def check_current_process_capabilities():
    """
    Read capabilities of the current process from /proc/self/status.
    CapEff (effective), CapPrm (permitted), CapInh (inheritable) are hex bitmasks.
    """
    print("[*] Current Process Capabilities (/proc/self/status)")
    print("-" * 50)
    cap_fields = ["CapInh", "CapPrm", "CapEff", "CapBnd", "CapAmb"]
    try:
        with open("/proc/self/status", "r") as f:
            for line in f:
                key = line.split(":")[0].strip()
                if key in cap_fields:
                    # Value is a hex bitmask; decode meaningful bits
                    hex_val = line.split(":")[1].strip()
                    print(f"  {key}: {hex_val} (decimal: {int(hex_val, 16)})")
    except PermissionError:
        print("  [!] Cannot read /proc/self/status")

def find_files_with_capabilities():
    """
    Enumerate files with capabilities set using 'getcap'.
    Dangerous capabilities on binaries allow privilege escalation.
    Best practice: Audit with 'getcap -r / 2>/dev/null' regularly.
    """
    print("\n[*] Files with Capabilities Set (requires getcap)")
    print("-" * 50)
    try:
        result = subprocess.run(
            ["getcap", "-r", "/usr/bin", "/usr/sbin", "/bin", "/sbin"],
            capture_output=True, text=True, timeout=10
        )
        if result.stdout.strip():
            for line in result.stdout.strip().split("\n"):
                print(f"  [FOUND] {line}")
                # Flag dangerous capabilities
                dangerous = ["cap_setuid", "cap_net_raw", "cap_sys_admin",
                             "cap_dac_override", "cap_sys_ptrace", "cap_sys_module"]
                if any(d in line.lower() for d in dangerous):
                    print(f"    [!!!] DANGEROUS CAPABILITY DETECTED - potential privesc vector")
        else:
            print("  No capabilities found in common binary paths.")
    except FileNotFoundError:
        print("  [!] 'getcap' not found. Install: apt install libcap2-bin")
    except subprocess.TimeoutExpired:
        print("  [!] getcap timed out")

def demonstrate_cap_setuid_escalation():
    """
    EDUCATIONAL: If a Python binary has cap_setuid+ep, an attacker can call
    os.setuid(0) to become root without knowing the root password.
    
    Example attack (DO NOT RUN on production):
      sudo setcap cap_setuid+ep /usr/bin/python3  # misconfiguration
      python3 -c "import os; os.setuid(0); os.system('/bin/bash')"
    
    Detection: Check python3 capabilities with: getcap /usr/bin/python3
    Mitigation: Never assign cap_setuid to scripting interpreters.
    """
    print("\n[*] cap_setuid Escalation Demo (safe simulation)")
    print("-" * 50)
    current_uid = os.getuid()
    current_euid = os.geteuid()
    print(f"  Current UID:  {current_uid} ({'root' if current_uid == 0 else 'non-root'})")
    print(f"  Current EUID: {current_euid} ({'root' if current_euid == 0 else 'non-root'})")
    if current_euid == 0:
        print("  [!] Running as root - cap_setuid would be redundant here")
    else:
        print("  [*] If this Python binary had cap_setuid, attacker could call:")
        print("      os.setuid(0
