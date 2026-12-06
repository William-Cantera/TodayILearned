"""
Today I Learned Example: Docker Container Escape Vectors
Date: 2026-12-05
"""

#!/usr/bin/env python3
# =============================================================================
# Docker Container Escape Vectors - Educational Demonstration
# =============================================================================
# PURPOSE: This script demonstrates common Docker container escape vectors
# from a DEFENSIVE security perspective. Understanding these attack paths
# helps security engineers harden container deployments and detect misconfigurations.
#
# WHEN TO USE: Security audits, CTF challenges, penetration testing engagements
# (with explicit written authorization), and container hardening reviews.
#
# LEGAL WARNING: Only run against systems you own or have written permission
# to test. Unauthorized use is illegal under the CFAA and equivalent laws.
# =============================================================================

import os
import stat
import platform
import subprocess
import json

def check_privileged_mode():
    """
    Escape Vector 1: Privileged Container
    A --privileged container has full host capabilities and can mount
    the host filesystem, making escape trivial via /dev/sda or similar.
    Defense: Never run containers with --privileged unless absolutely required.
    """
    print("\n[1] Checking for privileged mode...")
    # /proc/self/status exposes CapEff (effective capabilities bitmask)
    try:
        with open("/proc/self/status") as f:
            for line in f:
                if line.startswith("CapEff"):
                    cap_hex = int(line.split()[1], 16)
                    # Full capabilities = 0x3fffffffff (privileged container)
                    is_privileged = cap_hex == 0x3fffffffff
                    print(f"    CapEff: {hex(cap_hex)} | Privileged: {is_privileged}")
                    if is_privileged:
                        print("    [!] RISK: Container is privileged - host escape possible via /dev mounts")
    except FileNotFoundError:
        print("    Not running on Linux or /proc unavailable")

def check_docker_socket():
    """
    Escape Vector 2: Exposed Docker Socket
    If /var/run/docker.sock is mounted inside the container, an attacker
    can spawn a new privileged container mounting the host root filesystem.
    Defense: Never mount the Docker socket unless absolutely necessary.
    """
    print("\n[2] Checking for Docker socket exposure...")
    socket_path = "/var/run/docker.sock"
    if os.path.exists(socket_path):
        mode = os.stat(socket_path).st_mode
        print(f"    [!] RISK: Docker socket found at {socket_path}")
        print(f"    Socket permissions: {oct(mode)}")
        print("    Escape: curl --unix-socket /var/run/docker.sock http://localhost/containers/json")
    else:
        print("    Docker socket not found (good)")

def check_sensitive_mounts():
    """
    Escape Vector 3: Sensitive Host Path Mounts
    Mounting sensitive host directories (/, /etc, /proc/sysrq-trigger)
    can allow reading secrets, modifying host configs, or triggering reboots.
    Defense: Use read-only mounts, avoid mounting sensitive paths.
    """
    print("\n[3] Checking for sensitive host mounts...")
    sensitive = ["/etc/shadow", "/etc/crontab", "/root", "/proc/sysrq-trigger"]
    try:
        with open("/proc/mounts") as f:
            mounts = f.read()
        for path in sensitive:
            if path in mounts:
                print(f"    [!] RISK: Sensitive path in mounts: {path}")
    except Exception as e:
        print(f"    Could not read mounts: {e}")

def check_namespace_isolation():
    """
    Escape Vector 4: Shared PID/Network Namespace
    Running with --pid=host or --network=host reduces isolation.
    An attacker can inspect host processes or bind to host network interfaces.
    Defense: Always use isolated namespaces (default Docker behavior).
    """
    print("\n[4] Checking namespace isolation...")
    # Compare container's namespace inodes with expected isolated values
    namespaces = ["pid", "net", "mnt", "uts"]
    for ns in namespaces:
        ns_path = f"/proc/self/ns/{ns}"
        try:
            ns_info = os.readlink(ns_path)
            print(f"    Namespace {ns}: {ns_info}")
        except Exception:
            print(f"    Could not read {ns} namespace")

def check_writable_cgroups():
    """
    Escape Vector 5: Writable cgroup release_agent (CVE-2022-0492 style)
    If cgroups v1 is writable and release_agent is accessible, an attacker
    can execute arbitrary commands on the host when a cgroup becomes empty.
    Defense: Use cgroups v2, apply seccomp/AppArm
