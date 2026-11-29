# TIL: Docker Container Escape Vectors

*Date: 2026-11-28*

## Summary / Problem Statement

Running workloads in Docker containers doesn't automatically mean they're isolated from the host. Several well-known **escape vectors** allow a compromised or malicious container to break out and gain access to the underlying host system — a critical concern in multi-tenant or production environments.

---

## Key Concepts & Technical Details

**1. Privileged Containers (`--privileged`)**
- Grants the container nearly all Linux capabilities and access to all host devices.
- A process inside can mount the host filesystem directly: `mount /dev/sda1 /mnt` and then `chroot` into it.
- Effectively removes the container boundary entirely.

**2. Dangerous Volume Mounts**
- Mounting sensitive host paths like `-v /:/host` or `-v /etc:/etc` exposes critical files.
- Mounting the **Docker socket** (`-v /var/run/docker.sock:/var/run/docker.sock`) is especially dangerous — it lets the container spawn new privileged containers on the host.

**3. Capability Abuse (`--cap-add`)**
- `CAP_SYS_ADMIN` alone enables mounting filesystems, loading kernel modules, and more.
- `CAP_NET_ADMIN` can allow traffic interception across the host network.
- Adding capabilities à la carte feels safer than `--privileged` but can be equally dangerous.

**4. Kernel Exploits**
- Containers share the host kernel. An unpatched kernel vulnerability (e.g., Dirty COW, runc CVE-2019-5736) can be exploited from inside a container to escalate to host root.

**5. Misconfigured `seccomp` / AppArmor**
- Default profiles block many dangerous syscalls. Disabling them (`--security-opt seccomp=unconfined`) removes a key defense layer.

---

## Practical Takeaway / Real-world Gotcha

> **The Docker socket is a root backdoor.** Mounting it into a CI/CD container for "Docker-in-Docker" builds is a common pattern — and a common mistake.

- **Never** run containers with `--privileged` unless absolutely necessary.
- Audit all volume mounts in `docker-compose.yml` files, especially in automated pipelines.
- Use **rootless Docker** or tools like **gVisor** / **Kata Containers** for stronger isolation.
- Keep the host kernel patched — container security is only as strong as the kernel beneath it.
