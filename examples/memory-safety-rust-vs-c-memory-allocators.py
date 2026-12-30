"""
Today I Learned Example: Memory Safety: Rust vs C Memory Allocators
Date: 2026-12-29
"""

# Memory Safety: Rust vs C Memory Allocators
# This script demonstrates memory safety concepts by simulating how
# Rust's ownership model prevents common C memory errors like
# use-after-free, double-free, and buffer overflows.

import ctypes
import sys
from typing import Optional

# =============================================================================
# SIMULATING C-STYLE MEMORY MANAGEMENT (Unsafe, error-prone)
# C allocators use malloc/free with no ownership tracking.
# This leads to dangling pointers, double-frees, and leaks.
# =============================================================================

class CStyleAllocator:
    """Simulates C malloc/free behavior - tracks allocations manually."""
    
    def __init__(self):
        self.allocations = {}   # address -> (data, freed) — C has NO such tracking!
        self._next_addr = 1000  # Simulated memory addresses
    
    def malloc(self, size: int) -> int:
        """Allocate memory, return raw address (like C malloc)."""
        addr = self._next_addr
        self._next_addr += size
        self.allocations[addr] = (bytearray(size), False)
        print(f"  [C malloc]  Allocated {size} bytes at address {addr:#06x}")
        return addr
    
    def free(self, addr: int):
        """Free memory — C does NOT prevent double-free or use-after-free!"""
        if addr not in self.allocations:
            print(f"  [C free]    ERROR: Invalid address {addr:#06x}! Undefined behavior!")
            return
        _, already_freed = self.allocations[addr]
        if already_freed:
            print(f"  [C free]    DOUBLE-FREE at {addr:#06x}! Heap corruption!")  # Bug!
        else:
            self.allocations[addr] = (self.allocations[addr][0], True)
            print(f"  [C free]    Freed {addr:#06x} (dangling pointer still exists!)")
    
    def read(self, addr: int) -> Optional[bytearray]:
        """C allows reading freed memory — use-after-free vulnerability!"""
        if addr in self.allocations:
            data, freed = self.allocations[addr]
            if freed:
                print(f"  [C read]    USE-AFTER-FREE at {addr:#06x}! Security vulnerability!")
            return data  # Returns garbage or exploitable data
        return None

# =============================================================================
# SIMULATING RUST-STYLE MEMORY MANAGEMENT (Safe, ownership-based)
# Rust enforces single ownership: only ONE owner, freed when owner drops.
# The borrow checker prevents use-after-free and double-free at compile time.
# =============================================================================

class RustStyleOwner:
    """Simulates Rust's ownership model — one owner, automatic drop."""
    
    def __init__(self, size: int, allocator: dict):
        self._addr = id(self)         # Unique address tied to this owner
        self._data = bytearray(size)
        self._dropped = False
        self._registry = allocator    # Shared registry to enforce uniqueness
        self._registry[self._addr] = self
        print(f"  [Rust alloc] Allocated {size} bytes, owner={self._addr:#06x}")
    
    def read(self) -> bytearray:
        """Rust's borrow checker ensures you cannot read after drop."""
        if self._dropped:
            raise RuntimeError("USE-AFTER-FREE prevented! Value already dropped.")
        return self._data
    
    def drop(self):
        """Explicit drop (Rust does this automatically via RAII/Drop trait)."""
        if self._dropped:
            raise RuntimeError("DOUBLE-FREE prevented! Already dropped.")
        self._dropped = True
        del self._registry[self._addr]
        print(f"  [Rust drop]  Freed {self._addr:#06x} — owner invalidated immediately.")

# =============================================================================
# DEMONSTRATION: Show C bugs vs Rust safety guarantees
# Best Practice: Always prefer RAII/ownership patterns over manual memory mgmt.
# =============================================================================

def demonstrate_c_bugs():
    print("\n--- C Allocator: Demonstrating Memory Bugs ---")
    c = CStyleAllocator()
    addr = c.malloc(64)
    c.free(addr)
    c.read(addr)       # Use-after-free: C allows this silently
    c.free(addr)       # Double-free:    C causes heap corruption

def demonstrate_rust_safety():
    print("\n--- Rust Allocator: Memory Safety Enforced ---")
    registry = {}
    owner = RustStyleOwner(64, registry)
    owner.read()       # OK: owner is alive
    owner.drop()       # Safe drop
    try:
        owner.read()   # Rust would catch this at COMPILE TIME
    except
