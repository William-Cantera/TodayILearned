# TIL: Memory Safety: Rust vs C Memory Allocators

*Date: 2026-12-22*

## Summary / Problem Statement

Managing memory manually in C is powerful but notoriously error-prone. Rust's ownership model fundamentally changes how memory allocation and deallocation work, eliminating entire classes of bugs at compile time rather than runtime.

---

## Key Concepts & Technical Details

**C Memory Allocator (`malloc`/`free`)**
- Memory is allocated on the heap via `malloc` and must be explicitly freed with `free`
- The programmer is solely responsible for tracking ownership and lifetime
- Common failure modes include:
  - **Use-after-free**: accessing memory after calling `free`
  - **Double-free**: calling `free` twice on the same pointer
  - **Memory leaks**: forgetting to call `free` entirely
  - **Buffer overflows**: writing past allocated boundaries

**Rust Memory Allocator (Ownership + `Box<T>`)**
- Rust uses a system allocator under the hood (same `malloc`/`free` at the OS level), but enforces rules at compile time via its **ownership system**
- Key rules enforced by the borrow checker:
  - Every value has exactly **one owner**
  - When the owner goes out of scope, memory is **automatically freed** (via `Drop` trait)
  - You cannot have a dangling pointer — the compiler rejects it
- `Box<T>` is the primary heap allocation primitive; `drop()` is called deterministically, not via GC

**Side-by-side comparison:**

| Concern | C | Rust |
|---|---|---|
| Deallocation | Manual (`free`) | Automatic (scope-based `Drop`) |
| Use-after-free | Possible at runtime | Compile-time error |
| Double-free | Possible at runtime | Impossible by design |
| Memory leaks | Common | Possible but rare (`Rc` cycles) |

---

## Practical Takeaway / Real-world Gotcha

> Rust doesn't use a garbage collector — it's **zero-cost memory safety**.

The gotcha: Rust can still leak memory using `std::mem::forget()` or reference-counted cycles with `Rc<RefCell<T>>`. Memory safety in Rust means **no undefined behavior**, not a guarantee of zero leaks. When auditing Rust code for leaks, check for `Rc` cycles and consider using `Weak<T>` to break them.
