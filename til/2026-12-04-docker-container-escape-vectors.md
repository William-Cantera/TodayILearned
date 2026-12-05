# TIL: Docker Container Escape Vectors

*Date: 2026-12-04*

## Summary / Problem Statement

Running workloads inside Docker containers doesn't automatically mean they're isolated from the host. Several well-known **container escape vectors** allow a compromised or malicious container to break out and gain access to the underlying host system — a critical concern in shared or multi-tenant environments.

---

## Key Concepts & Technical Details

Container escapes exploit misconfigurations or kernel-level weaknesses. The most common vectors include:

- **Privileged Mode (`--privileged`)**
  Grants the container nearly full access to the host kernel and devices. An attacker can mount the host filesystem directly via `/dev/sda` and read or modify any file.

- **Exposed Docker Socket (`-v /var/run/docker.sock:/var/run/docker.sock`)**
  Mounting the Docker daemon socket inside a container gives it the ability to spin up *new* containers with arbitrary mounts — effectively full host compromise. This is one of the most common misconfigurations in CI/CD pipelines.

- **Dangerous Capabilities (`--cap-add`)**
  Capabilities like `CAP_SYS_ADMIN`, `CAP_NET_ADMIN`, or `CAP_SYS_PTRACE` can be abused to manipulate namespaces, ptrace host processes, or load kernel modules.

- **Host Namespace Sharing (`--pid=host`, `--network=host`, `--ipc=host`)**
  Sharing namespaces removes core isolation boundaries. With `--pid=host`, a container can see and signal all host processes.

- **Kernel Exploits**
  Containers share the host kernel. Unpatched kernel vulnerabilities (e.g., `runc` CVE-2019-5736, Dirty Pipe CVE-2022-0847) can be triggered from inside a container to overwrite host binaries or escape entirely.

---

## Practical Takeaway / Real-world Gotcha

> **Never assume "it's in a container" means it's safe.**

Key hardening steps:

- Audit all `docker run` flags and `docker-compose.yml` files for `--privileged`, socket mounts, or host namespace flags
- Run containers as **non-root users** (`USER` in Dockerfile)
- Use **seccomp profiles** and **AppArmor/SELinux** to restrict syscalls
- Keep the host kernel and container runtime **patched** — escape CVEs target the runtime layer, not just the app
- Consider **rootless Docker** or **gVisor** for stronger isolation in sensitive environments

The Docker socket misconfiguration alone accounts for a significant portion of real-world container breakouts found in penetration tests.
