"""
Today I Learned Example: Docker Container Escape Vectors
Date: 2026-12-21
"""

#!/usr/bin/env python3
"""
Docker Container Escape Vectors - Educational Demonstration
This script demonstrates common container escape vectors for security education.
Understanding these vectors helps defenders harden container deployments.
USE ONLY IN AUTHORIZED ENVIRONMENTS - Never test against systems you don't own.
"""

import os
import stat
import subprocess
import sys
import platform

def check_privileged_mode():
    """
    Privileged containers have full host capabilities.
    When --privileged is set, the container can mount host filesystems,
    access all devices, and load kernel modules - effectively escaping isolation.
    Best practice: NEVER run production containers with --privileged.
    """
    print("\n[1] Checking for Privileged Mode...")
    # /proc/self/status contains CapEff (effective capabilities)
    # A fully privileged container shows CapEff: 0000003fffffffff or similar full mask
    try:
        with open("/proc/self/status") as f:
            for line in f:
                if line.startswith("CapEff"):
                    cap_value = int(line.split(":")[1].strip(), 16)
                    # 0x3FFFFFFFFF = all capabilities enabled (dangerous)
                    is_privileged = cap_value >= 0x3FFFFFFFFF
                    print(f"  CapEff: {hex(cap_value)} | Privileged: {is_privileged}")
                    if is_privileged:
                        print("  [!] Container appears privileged - host device access possible!")
    except FileNotFoundError:
        print("  [i] Not running on Linux - skipping capability check.")

def check_docker_socket_exposure():
    """
    Exposing /var/run/docker.sock inside a container is a critical escape vector.
    With socket access, an attacker can spawn a NEW privileged container that
    mounts the host filesystem, achieving full host compromise.
    Best practice: Never mount the Docker socket into containers.
    """
    print("\n[2] Checking for Docker Socket Exposure...")
    socket_path = "/var/run/docker.sock"
    if os.path.exists(socket_path):
        s = os.stat(socket_path)
        # Check if the socket is writable by current user
        writable = bool(s.st_mode & stat.S_IWOTH) or os.access(socket_path, os.W_OK)
        print(f"  [!] Docker socket found at {socket_path} | Writable: {writable}")
        print("  [!] An attacker could: docker run -v /:/host --privileged alpine chroot /host")
    else:
        print("  [+] Docker socket NOT exposed - good.")

def check_sensitive_mounts():
    """
    Containers that mount sensitive host paths (/etc, /proc, /sys, host root /)
    can read/write critical host files. Mounting /proc/sysrq-trigger or
    /sys/kernel/debug gives kernel-level access.
    Best practice: Use read-only mounts and avoid mounting sensitive host paths.
    """
    print("\n[3] Checking for Sensitive Host Mounts...")
    dangerous_mounts = ["/etc/shadow", "/etc/crontab", "/root", "/proc/sysrq-trigger",
                        "/sys/kernel/debug", "/host", "/hostfs"]
    try:
        with open("/proc/mounts") as f:
            mounts_data = f.read()
        for path in dangerous_mounts:
            if path in mounts_data:
                print(f"  [!] Sensitive path mounted: {path}")
    except FileNotFoundError:
        print("  [i] /proc/mounts not available on this platform.")

def check_namespace_isolation():
    """
    Containers should run in separate PID, network, and mount namespaces.
    If a container shares the host PID namespace (--pid=host), it can
    send signals to host processes or ptrace them for code injection.
    Best practice: Never use --pid=host, --network=host, or --ipc=host in production.
    """
    print("\n[4] Checking Namespace Isolation...")
    # Compare container's PID namespace inode with expected isolation
    # In a properly isolated container, /proc/1/ns/pid differs from host init
    try:
        ns_pid = os.readlink("/proc/self/ns/pid")
        ns_net = os.readlink("/proc/self/ns/net")
        print(f"  PID namespace : {ns_pid}")
        print(f"  NET namespace : {ns_net}")
        # PID 1 in isolated container should be container's init, not host's
        result = subprocess.run(["cat", "/proc/1/cmdline"], capture_output=True, text=True)
        pid1_cmd = result.stdout.replace('\x00', ' ').strip()
