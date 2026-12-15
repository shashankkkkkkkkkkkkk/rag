# Python Internals: Memory Management, Garbage Collection, Bytecode, and Free-Threading

## 1. CPython `PyObject` Layout and Memory Allocator

In CPython (the reference implementation of Python), every value—integers, strings, functions, classes, and modules—is a heap-allocated C struct. Understanding how CPython lays out objects in memory explains why Python objects carry per-object overhead and why certain operations behave the way they do.

### `PyObject` and `PyVarObject`
Every Python object begins with a `PyObject` header (defined in `Include/object.h`):

```c
// Conceptual CPython 3.11+ layout
typedef struct _object {
    Py_ssize_t ob_refcnt;   // Reference count (8 bytes on 64-bit)
    PyTypeObject *ob_type;  // Pointer to the object's type (8 bytes on 64-bit)
} PyObject;
```

Variable-sized objects (such as `list`, `tuple`, `str`, `bytes`, and `int`) extend this with `PyVarObject`, adding `ob_size` (the number of items or digits):

```c
typedef struct {
    PyObject ob_base;
    Py_ssize_t ob_size;     // Number of items in variable part
} PyVarObject;
```

Because of this header, even a minimal Python integer (`int`) occupies **28 bytes** on 64-bit CPython (`ob_refcnt` + `ob_type` + `ob_size` + at least one 30-bit digit), and an empty `list` occupies **56 bytes** plus the pointer array when elements are added.

```python
import sys

print(sys.getsizeof(0))       # 28 bytes
print(sys.getsizeof(1))       # 28 bytes
print(sys.getsizeof(2**60))   # 36 bytes (arbitrary-precision digits)
print(sys.getsizeof([]))      # 56 bytes (empty list header)
print(sys.getsizeof({}))      # 64 bytes (empty dict header)
```

> **Note:** `sys.getsizeof(obj)` returns only the **shallow** size of `obj` itself (including its internal buffer if owned, like a list's pointer array), **not** the size of the objects it references.

### The PyMalloc Allocator Hierarchy
Calling the OS `malloc()`/`free()` for millions of tiny objects is slow and causes heap fragmentation. CPython uses **pymalloc**, a specialized small-object allocator for requests $\le 512$ bytes:

1. **Arenas (256 KiB)**: Large chunks requested from the OS via `mmap()` or `VirtualAlloc()`.
2. **Pools (4 KiB)**: Each arena is divided into 64 pools (matching typical OS page size). Every pool serves blocks of a single **size class** (multiples of 8 or 16 bytes, e.g., 16B, 32B, 48B).
3. **Blocks (8 to 512 bytes)**: Fixed-size slots inside a pool where individual `PyObject` instances live.

Objects larger than 512 bytes bypass pymalloc and go directly to the system C `malloc()`. Furthermore, specialized types like `list` and `tuple` maintain small **freelists** (internal caches of recently freed headers) to recycle memory without even touching pymalloc.

### Object Interning and Small-Integer Caching
To save memory and speed up comparisons, CPython pre-allocates or interns certain immutable objects:
- **Small integers (`[-5, 256]`)**: Pre-allocated at interpreter startup as singletons. `a = 256; b = 256; a is b` is `True`, whereas `x = 257; y = 257; x is y` may be `False` across separate statements (though the compiler's constant folding can merge literals within the same code block).
- **String interning**: Identifier-like strings (ASCII letters, digits, underscores) and short strings are often interned automatically. You can force interning with `sys.intern(s)` to turn repeated string equality checks (`s1 == s2`) into $O(1)$ pointer comparisons (`s1 is s2`).

---

## 2. Reference Counting and `sys.getrefcount()` Edge Cases

CPython's **primary** memory reclamation mechanism is **deterministic reference counting**. Every time a new reference to an object is created (variable assignment, passing as an argument, appending to a list), `ob_refcnt` increments (`Py_INCREF`). Every time a reference leaves scope, is reassigned, or is deleted (`del`), `ob_refcnt` decrements (`Py_DECREF`).

When `ob_refcnt` reaches `0`, CPython **immediately** deallocates the object and decrements the reference counts of any objects it owned.

### `sys.getrefcount()` Quirk and Edge Cases
When inspecting reference counts with `sys.getrefcount(obj)`, remember that **passing `obj` as an argument creates a temporary reference** on the call stack:

```python
import sys

a = [1, 2, 3]
print(sys.getrefcount(a))  # 2: one from 'a', one from the getrefcount() parameter

b = a
print(sys.getrefcount(a))  # 3: 'a', 'b', and getrefcount() parameter

del b
print(sys.getrefcount(a))  # 2
```

Other common edge cases that surprise developers:
1. **Immortal Objects (PEP 683, Python 3.12+)**: Objects like `None`, `True`, `False`, small ints `[-5, 256]`, and static types are marked **immortal** (`ob_refcnt` set to a special sentinel like `0xFFFFFFFF` or `2**32 - 1`). `Py_INCREF` and `Py_DECREF` become no-ops on them, eliminating cache-line bouncing across threads and copy-on-write page faults after `os.fork()`.
   ```python
   import sys
   print(sys.getrefcount(None))  # Very large sentinel (e.g., 4294967295 or 1000000000+)
   ```
2. **Compiler Constant Folding**: Inside a single function or module compilation unit, identical immutable literals may share the same `co_consts` entry, inflating their refcount.
3. **REPL `_` Variable**: In interactive shells, the last evaluated expression is bound to `_`, holding an extra reference.

### The Fatal Flaw: Reference Cycles
Reference counting cannot reclaim **reference cycles** (also called cyclic garbage), because every object in the cycle keeps `ob_refcnt >= 1` even when unreachable from the program:

```python
class Node:
    def __init__(self, name):
        self.name = name
        self.peer = None

n1 = Node("A")
n2 = Node("B")
n1.peer = n2
n2.peer = n1

del n1, n2  # Both Node objects still have ob_refcnt == 1!
```

Without a secondary collector, `n1` and `n2` would leak forever.

---

## 3. Generational Cyclic Garbage Collector (`gc`)

To break reference cycles, CPython supplements reference counting with a **generational cyclic garbage collector** (`gc` module).

### Which Objects Are Tracked?
Only **mutable container types** (objects that can hold references to other objects—`list`, `dict`, `set`, `tuple` containing mutable items, user-defined class instances, functions, frames) can participate in a cycle. Atomic types like `int`, `float`, `str`, and `bytes` are **never** tracked by the cyclic GC, saving memory (`PyGC_Head` overhead) and scan time.

```python
import gc

print(gc.is_tracked(42))          # False
print(gc.is_tracked("hello"))     # False
print(gc.is_tracked((1, 2, 3)))   # False (tuple of untracked ints)
print(gc.is_tracked(([1], 2)))    # True  (tuple contains a tracked list)
print(gc.is_tracked([]))          # True
```

### Generations and Thresholds
Based on the **weak generational hypothesis** (most objects die young), CPython groups tracked containers into three generations: **Generation 0** (youngest), **Generation 1**, and **Generation 2** (oldest).

- New containers enter Generation 0.
- The GC tracks net allocations (`allocations - deallocations`) in Generation 0 and counts promotions in Generations 1 and 2.
- Default thresholds are `(700, 10, 10)`:
  - When Generation 0 net allocations exceed `700`, a Gen 0 collection runs; survivors are promoted to Gen 1.
  - When Gen 0 collections reach `10`, a Gen 1 collection runs (collecting Gen 0 + Gen 1); survivors move to Gen 2.
  - When Gen 1 collections reach `10`, a full Gen 2 collection runs across all tracked containers.

```python
import gc

print(gc.get_threshold())  # (700, 10, 10)
print(gc.get_count())      # e.g., (245, 3, 1)

# Manually trigger a full collection (returns count of unreachable objects freed)
freed = gc.collect()
```

### How Cycle Detection Works (Tri-Color / `gc_refs` Subtracting)
1. For every object in the collected generation(s), CPython copies `ob_refcnt` into a temporary `gc_refs` field.
2. It iterates over every tracked object's outgoing references (`tp_traverse`) and decrements the target's `gc_refs`.
3. Any object whose `gc_refs` drops to `0` is only referenced by other objects within the collected set—meaning it is part of an **isolated cycle**.
4. Objects reachable from outside the cycle (`gc_refs > 0`) and anything they transitively reference are marked reachable; the remaining unreachable cyclic objects are finalized and freed.

### Finalizers (`__del__`) and PEP 442
Prior to Python 3.4, cyclic objects with custom `__del__` methods could not be safely collected and were placed in `gc.garbage` (leaking permanently) because CPython could not guess a safe destruction order. **PEP 442** fixed this: CPython now invokes `__del__` on cyclic objects, clears their references (`tp_clear`), and reclaims them unless `__del__` resurrects the object by storing `self` somewhere reachable.

### Production Pattern: `gc.disable()` in Pre-Fork Workers
In `os.fork()` servers (like Gunicorn), mutating `PyGC_Head` pointers during GC scans dirties shared memory pages, defeating Copy-on-Write (CoW). Companies like Instagram famously used `gc.disable()` after loading application state (or `gc.freeze()` in Python 3.7+, which moves existing objects to a permanent generation excluded from future collections) to keep CoW memory shared across worker processes.

---

## 4. Weak References (`weakref`)

A **weak reference** allows you to refer to an object **without incrementing its `ob_refcnt`**. When the last strong reference disappears, the object is deallocated normally, and the weak reference automatically resolves to `None`.

### Core `weakref` Tools

| Tool | Behavior | Common Use Case |
| :--- | :--- | :--- |
| `weakref.ref(obj)` | Returns callable returning `obj` or `None` | Manual cache or parent-child backlinks |
| `weakref.proxy(obj)` | Transparent proxy; raises `ReferenceError` if dead | Drop-in replacement without `()` call |
| `WeakKeyDictionary` | Keys are weakrefs; entries vanish when key dies | Attaching metadata to objects without modifying them |
| `WeakValueDictionary` | Values are weakrefs; entries vanish when value dies | Object caches / flyweight registries |
| `WeakSet` | Set of weakrefs; dead items auto-removed | Observer / event-listener registries |
| `weakref.finalize(obj, cb)` | Registers cleanup callback when `obj` is GC'd | Safer, deterministic alternative to `__del__` |

```python
import weakref

class Image:
    def __init__(self, path):
        self.path = path

cache = weakref.WeakValueDictionary()

img = Image("banner.png")
cache["banner"] = img
print("banner" in cache)  # True

del img                   # Last strong reference gone -> Image freed immediately
print("banner" in cache)  # False
```

> **Limitation:** Built-in types `int`, `float`, `str`, `tuple`, `list`, and `dict` do **not** support weak references directly (they lack a `__weakref__` slot to save memory). User-defined classes support weak references by default unless they define `__slots__` without including `"__weakref__"`.

---

## 5. Bytecode Inspection (`dis`) and Frame Objects

Python is a **bytecode-compiled, stack-based virtual machine**. Source code is parsed into an AST, compiled into a `CodeType` object (`__code__`), and executed by CPython's evaluation loop (`_PyEval_EvalFrameDefault`).

### Inspecting Bytecode with `dis`

```python
import dis

def compute(x, y):
    total = x * 2 + y
    return total

dis.dis(compute)
```

Typical CPython 3.11+ output:
```text
  4           0 RESUME                   0

  5           2 LOAD_FAST                0 (x)
              4 LOAD_CONST               1 (2)
              6 BINARY_OP                5 (*)
             10 LOAD_FAST                1 (y)
             12 BINARY_OP                0 (+)
             16 STORE_FAST               2 (total)

  6          18 LOAD_FAST                2 (total)
             20 RETURN_VALUE
```

Key opcodes to recognize:
- **`LOAD_FAST` / `STORE_FAST`**: $O(1)$ array-indexed access to local variables (`co_varnames`). Much faster than `LOAD_GLOBAL` (dictionary lookup).
- **`LOAD_CONST`**: Loads compile-time constants from `co_consts`.
- **`LOAD_GLOBAL` / `LOAD_NAME`**: Dictionary lookup in globals/builtins.
- **`BINARY_OP`**: Unified binary operator opcode (introduced in Python 3.11).

### Adaptive Specializing Interpreter (PEP 659, Python 3.11+)
In Python 3.11+, after a bytecode instruction executes a few times with consistent types, CPython **specializes** it in-place (e.g., `BINARY_OP` becomes `BINARY_OP_ADD_INT`, `LOAD_ATTR` becomes `LOAD_ATTR_INSTANCE_VALUE`). You can inspect these runtime specializations via:

```python
dis.dis(compute, adaptive=True)
```

### `CodeType` vs `FrameType`

| Aspect | `CodeType` (`fn.__code__`) | `FrameType` (`sys._getframe()`) |
| :--- | :--- | :--- |
| **Nature** | Immutable, static blueprint of compiled code | Mutable, live execution state of one call |
| **Lifetime** | Lives as long as the function/module exists | Created on call, destroyed on return/exception |
| **Key Attributes** | `co_code`, `co_consts`, `co_varnames`, `co_names`, `co_freevars`, `co_cellvars` | `f_locals`, `f_globals`, `f_back` (caller frame), `f_lasti` (instruction offset), `f_lineno` |

```python
import inspect

def trace_caller():
    frame = inspect.currentframe()
    caller = frame.f_back
    print(f"Called from {caller.f_code.co_name} at line {caller.f_lineno}")
```

---

## 6. PEP 703: Free-Threaded Python (No-GIL)

Historically, CPython relied on the **Global Interpreter Lock (GIL)** to protect `ob_refcnt` and internal C structures from data races. **PEP 703** (introduced experimentally in **Python 3.13** via the `python3.13t` / `python3.13t.exe` build, and expanded in 3.14) makes the GIL optional, enabling true multi-core parallelism for Python threads.

### Key Architectural Changes in Free-Threaded CPython
1. **Biased Reference Counting**: Every object tracks a `tid` (owning thread ID), a local refcount (`ob_ref_local`), and a shared atomic refcount (`ob_ref_shared`). The owning thread increments/decrements `ob_ref_local` **without** expensive atomic CPU instructions; other threads use atomic operations on `ob_ref_shared`.
2. **Immortalization**: Built-in singletons and module-level constants are immortalized so threads never contend on their refcounts.
3. **Mimalloc Allocator**: Replaces pymalloc with Microsoft's thread-safe **mimalloc**, providing lock-free per-thread heaps.
4. **Stop-the-World Cyclic GC**: Cyclic garbage collection pauses all Python threads briefly at safe eval-breaker points to trace object graphs safely without concurrent mutation.
5. **Per-Object Locks & Critical Sections**: Built-in containers (`list`, `dict`, `set`) use fine-grained per-object locks (`Py_BEGIN_CRITICAL_SECTION`) so individual operations like `d[k] = v` or `lst.append(x)` do not corrupt internal C memory.

> **Important Developer Caveat:** Free-threading makes CPython's *interpreter* thread-safe, **not** your application logic! Compound read-modify-write operations like `counter += 1` or `if k not in d: d[k] = 1` are still **non-atomic** across bytecode instructions and still require `threading.Lock`.

---

## 7. Memory & Execution Model Comparison

| Mechanism | Primary Purpose | Handles Cycles? | Deterministic? | Thread-Safe Without GIL? |
| :--- | :--- | :--- | :--- | :--- |
| **Reference Counting** | Immediate reclamation when `ob_refcnt == 0` | No | Yes | Only with biased/atomic refcounting (PEP 703) |
| **Cyclic GC (`gc`)** | Reclaim unreachable container cycles | Yes | No (threshold-triggered) | Yes (stop-the-world pause) |
| **Weak References (`weakref`)** | Non-owning references / caches | N/A (avoids creating strong refs) | Resolves to `None` immediately on free | Yes (with critical sections) |

---

## 8. Study Questions

1. **Why does `sys.getrefcount(x)` always return at least `2` for a newly created local variable `x = []`?**
   One reference is held by the local variable `x`, and a second temporary reference is created when `x` is passed as an argument to `sys.getrefcount()`.

2. **Why doesn't CPython's cyclic garbage collector track `int`, `str`, or `tuple` of `int`s?**
   Because scalar types (`int`, `str`) and tuples containing only untracked immutable objects cannot form reference cycles. Excluding them avoids `PyGC_Head` memory overhead and reduces GC scan time.

3. **What are CPython's default generational GC thresholds `(700, 10, 10)` and what do they mean?**
   Gen 0 runs when net container allocations (`allocs - deallocs`) exceed `700`. Gen 1 runs after `10` Gen 0 collections, and Gen 2 (full collection) runs after `10` Gen 1 collections.

4. **Why are `None`, `True`, and small integers marked "immortal" in Python 3.12+ (PEP 683)?**
   Immortal objects never modify `ob_refcnt` on `INCREF`/`DECREF`. This prevents CPU cache-line bouncing in multi-threaded code and avoids dirtying shared Copy-on-Write memory pages after `os.fork()`.

5. **What is the difference between `weakref.WeakValueDictionary` and a normal `dict` for caching?**
   A normal `dict` holds strong references, preventing cached objects from ever being garbage collected unless explicitly evicted. A `WeakValueDictionary` holds weak references to values, so entries are automatically removed as soon as no external strong references remain.

6. **Why is `LOAD_FAST` faster than `LOAD_GLOBAL` in CPython bytecode?**
   `LOAD_FAST` indexes directly into a fixed C array of local variable slots (`O(1)` pointer offset), whereas `LOAD_GLOBAL` must hash the variable name and perform dictionary lookups in the module globals and builtins namespaces.

7. **What is the difference between a `CodeType` object (`__code__`) and a `FrameType` object?**
   `CodeType` is the immutable, static compiled bytecode and metadata (`co_consts`, `co_varnames`) shared by all calls to a function. `FrameType` is a mutable runtime execution record created per call, holding `f_locals`, `f_lasti`, and `f_back`.

8. **In free-threaded Python (PEP 703, `python3.13t`), if `dict` and `list` have internal per-object locks, do you still need `threading.Lock` in user code?**
   Yes. Internal locks only prevent C-level memory corruption during single operations (e.g., `d[k] = v`). Compound Python-level operations such as `x += 1` or check-then-act (`if k not in d: d[k] = val`) span multiple bytecode instructions and remain vulnerable to race conditions.
