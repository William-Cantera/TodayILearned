"""
Today I Learned Example: Memory Safety: Rust vs C Memory Allocators
Date: 2026-12-09
"""

# Memory Safety: Rust vs C Memory Allocators
# This script demonstrates memory safety concepts by simulating how
# Rust's ownership model prevents memory errors that are common in C.
# We use Python to MODEL these behaviors (Python itself is memory-safe),
# showing what happens conceptually in each language.

import ctypes
import sys
from collections import defaultdict

# =============================================================================
# SIMULATING C-STYLE MEMORY MANAGEMENT (Manual, Unsafe)
# In C, the programmer manually calls malloc/free. Errors are common:
# - Use-after-free: accessing memory after it's been freed
# - Double-free: freeing the same memory twice
# - Memory leaks: forgetting to free allocated memory
# =============================================================================

class CStyleAllocator:
    """Simulates C's manual memory allocator with common pitfalls."""
    
    def __init__(self):
        self.heap = {}          # address -> (data, is_freed)
        self.next_addr = 1000   # simulated memory addresses
        self.leak_tracker = defaultdict(int)
    
    def malloc(self, size, label="unknown"):
        """Allocate memory — programmer must remember to free it."""
        addr = self.next_addr
        self.next_addr += size
        self.heap[addr] = {"data": bytearray(size), "freed": False, "label": label}
        self.leak_tracker[addr] += 1
        print(f"  [C malloc]  Allocated {size} bytes at addr={addr} ({label})")
        return addr
    
    def free(self, addr):
        """Free memory — no protection against double-free or use-after-free."""
        if addr not in self.heap:
            raise RuntimeError(f"  [C free] CORRUPTION: addr={addr} was never allocated!")
        if self.heap[addr]["freed"]:
            # DOUBLE-FREE BUG: Undefined behavior in real C, often exploitable
            raise RuntimeError(f"  [C free] DOUBLE-FREE BUG at addr={addr}! Undefined behavior!")
        self.heap[addr]["freed"] = True
        del self.leak_tracker[addr]
        print(f"  [C free]   Freed memory at addr={addr}")
    
    def read(self, addr):
        """Read from memory — no check if it was freed (use-after-free)."""
        if addr not in self.heap:
            raise RuntimeError(f"  [C read] SEGFAULT: addr={addr} not allocated!")
        if self.heap[addr]["freed"]:
            # USE-AFTER-FREE: Reading freed memory — undefined behavior in C
            raise RuntimeError(f"  [C read] USE-AFTER-FREE at addr={addr}! Security vulnerability!")
        return self.heap[addr]["data"]
    
    def check_leaks(self):
        leaked = len(self.leak_tracker)
        if leaked:
            print(f"  [C leak]   MEMORY LEAK: {leaked} allocation(s) never freed! {list(self.leak_tracker.keys())}")
        return leaked

# =============================================================================
# SIMULATING RUST-STYLE OWNERSHIP (Safe, Compile-time Checked)
# Rust enforces: one owner, borrow checker prevents dangling references.
# Errors caught at COMPILE TIME, not runtime crashes.
# =============================================================================

class RustStyleAllocator:
    """Simulates Rust's ownership model — errors caught before they happen."""
    
    def __init__(self):
        self.heap = {}
        self.next_addr = 2000
        self.owners = {}  # addr -> owner_name (only ONE owner allowed)
    
    def allocate(self, size, owner):
        """Box<T> equivalent — one owner, automatically freed when owner drops."""
        addr = self.next_addr
        self.next_addr += size
        self.heap[addr] = {"data": bytearray(size), "dropped": False}
        self.owners[addr] = owner
        print(f"  [Rust alloc] Allocated {size} bytes at addr={addr}, owner='{owner}'")
        return addr
    
    def move_ownership(self, addr, new_owner):
        """Rust MOVE semantics — old owner can no longer use the value."""
        old_owner = self.owners[addr]
        self.owners[addr] = new_owner
        print(f"  [Rust move]  Ownership moved from '{old_owner}' -> '{new_owner}'")
    
    def drop(self, addr, caller):
        """Dropping a value — Rust auto-calls this when owner goes out of scope."""
        if self.heap[addr]["dropped"]:
            # Rust PREVENTS this at compile time — shown here for contrast
            raise RuntimeError(f"  [Rust drop] COMPILE ERROR: '{caller}' can't drop already-dropped value!")
        if self.owners[addr] !=
