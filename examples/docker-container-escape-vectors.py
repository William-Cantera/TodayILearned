"""
Today I Learned Example: Docker Container Escape Vectors
Date: 2026-12-13
"""

#!/usr/bin/env python3
"""
Educational demonstration: Docker Container Escape Vectors
This script illustrates common container escape vectors for security education.
Understanding these vectors helps defenders harden container deployments.
USE ONLY IN AUTHORIZED ENVIRONMENTS - Never test against systems you don't own.
"""

import os
import stat
import subprocess
import sys

# =============================================================================
# PATTERN: Docker Container Escape Vectors
# PURPOSE: Demonstrate how misconfigured containers can be exploited
# USE CASE: Security audits, penetration testing (authorized), hardening guides
# BEST PRACTICE: Run containers with least privilege, read-only filesystems,
#                drop all capabilities, use seccomp/AppArmor profiles
# =============================================================================

def check_privileged_mode():
    """
    Vector 1: Privileged Container Escape
    A --privileged container has full host capabilities and can mount host devices.
    Attackers can mount the host filesystem via /dev/sdX or cgroup release_agent.
    Defense: Never run containers with --privileged unless absolutely necessary.
    """
    print("\n[Vector 1] Checking for privileged container mode...")
    # Check if container has SYS_ADMIN capability (key indicator of --privileged)
    try:
        with open("/proc/self/status", "r") as f:
            for line in f:
                if line.startswith("CapEff:"):
                    # CapEff: ffffffffffffffff means all capabilities (privileged)
                    cap_hex = int(line.split(":")[1].strip(), 16)
                    # SYS_ADMIN is bit 21; full caps = 0xffffffffffffffff
                    is_privileged = cap_hex == 0xffffffffffffffff
                    print(f"  Effective Capabilities (hex): {hex(cap_hex)}")
                    print(f"  Privileged mode detected: {is_privileged}")
                    if is_privileged:
                        print("  [!] RISK: Can mount host block devices and escape via cgroups")
    except FileNotFoundError:
        print("  Not running on Linux or /proc unavailable")

def check_docker_socket():
    """
    Vector 2: Exposed Docker Socket
    If /var/run/docker.sock is mounted inside a container, an attacker can
    spawn new privileged containers that mount the host filesystem.
    Defense: Never mount the Docker socket into containers.
    """
    print("\n[Vector 2] Checking for exposed Docker socket...")
    docker_sock = "/var/run/docker.sock"
    if os.path.exists(docker_sock):
        sock_stat = os.stat(docker_sock)
        is_writable = bool(sock_stat.st_mode & stat.S_IWOTH) or os.access(docker_sock, os.W_OK)
        print(f"  Docker socket found: {docker_sock}")
        print(f"  Writable by current user: {is_writable}")
        if is_writable:
            print("  [!] RISK: Can create privileged containers mounting host / filesystem")
    else:
        print("  Docker socket not found (good)")

def check_host_pid_namespace():
    """
    Vector 3: Shared Host PID Namespace (--pid=host)
    Sharing the host PID namespace allows the container to see and potentially
    interact with host processes, inject into them, or read their /proc entries.
    Defense: Never use --pid=host in production containers.
    """
    print("\n[Vector 3] Checking for shared host PID namespace...")
    # PID 1 in a container is typically the container init process
    # If PID 1 is a host system process (e.g., systemd), namespace is shared
    try:
        result = subprocess.run(["cat", "/proc/1/comm"], capture_output=True, text=True)
        pid1_name = result.stdout.strip()
        print(f"  PID 1 process name: {pid1_name}")
        host_inits = ["systemd", "init", "launchd"]
        if pid1_name in host_inits:
            print(f"  [!] RISK: Shared host PID namespace detected (PID 1 = {pid1_name})")
        else:
            print(f"  Container has isolated PID namespace (PID 1 = {pid1_name})")
    except Exception as e:
        print(f"  Could not determine PID namespace: {e}")

def check_sensitive_mounts():
    """
    Vector 4: Sensitive Host Path Mounts
    Mounting sensitive host paths (/etc, /root, /sys/fs/cgroup) gives
    attackers read/write access to host configuration and secrets.
    Defense: Audit all volume mounts; use read-only mounts where possible.
    """
    print("\n[Vector 4] Checking for sensitive host path m
