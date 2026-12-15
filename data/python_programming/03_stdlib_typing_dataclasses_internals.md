# Python Programming: Standard Library, Typing, Dataclasses, and CPython Internals

## 1. Type Hints & `dataclasses`
Python 3.5+ supports optional static type annotations checked by tools like `mypy`, `pyright`, and `ruff`.
```python
from dataclasses import dataclass, field
from typing import Protocol

class Serializable(Protocol):
    def to_dict(self) -> dict[str, object]: ...

@dataclass(frozen=True, slots=True)
class Course:
    code: str
    title: str
    tags: list[str] = field(default_factory=list)
```
- **`@dataclass`**: Auto-generates `__init__`, `__repr__`, and `__eq__`.
- **`frozen=True`**: Makes instances immutable (and hashable if all fields are hashable).
- **`slots=True`**: Uses `__slots__` instead of a per-instance `__dict__`, reducing memory footprint and speeding up attribute access.
- **`Protocol`**: Structural subtyping (static duck typing) without requiring explicit inheritance.

---

## 2. Essential Standard Library Modules
### `collections`
- **`deque`**: Double-ended queue with $O(1)$ `append`, `appendleft`, `pop`, `popleft` (prefer over `list.pop(0)` which is $O(n)$).
- **`Counter`**: Frequency map subclass of `dict` with `.most_common(k)`.
- **`defaultdict(factory)`**: Automatically initializes missing keys (e.g., `defaultdict(list)` for adjacency lists).
- **`namedtuple`**: Lightweight immutable tuple subclass with named fields.

### `itertools` & `functools`
- **`itertools`**: `chain`, `islice`, `product`, `permutations`, `combinations`, `groupby` (requires pre-sorted input).
- **`functools.lru_cache(maxsize=128)`** / **`@cache`**: Memoizes pure function calls to turn exponential recursion into $O(n)$ DP.
- **`functools.partial(func, *args)`**: Fixes a subset of arguments to create a specialized function.

---

## 3. CPython Memory & Object Internals
### Reference Counting & Cyclic GC
Every CPython object (`PyObject`) has a reference count (`ob_refcnt`).
- When `ob_refcnt` drops to `0`, memory is immediately deallocated.
- **Reference cycles** (e.g., `a.ref = b; b.ref = a`) never reach 0 via refcounting alone; Python's **generational cyclic garbage collector** (`gc` module, generations 0, 1, 2) periodically detects and collects unreachable cycles.

### Shallow Copy vs Deep Copy (`copy` module)
- **Assignment (`b = a`)**: Both names bind to the exact same object.
- **Shallow Copy (`copy.copy(a)` or `a.copy()` or `a[:]`)**: Creates a new outer container, but nested mutable objects are still shared.
- **Deep Copy (`copy.deepcopy(a)`)**: Recursively clones the outer container and all nested objects.

### Small Integer & String Interning
CPython caches small integers (`-5` to `256`) and identifier-like strings. Never rely on `is` for value comparison of integers or strings—always use `==`.

---

## 4. Study Questions
1. **Why is `collections.deque` preferred over `list` for a FIFO queue?**
   `list.pop(0)` shifts all remaining elements ($O(n)$), whereas `deque.popleft()` is $O(1)$.
2. **What does `__slots__` do in a Python class?**
   It replaces the per-instance `__dict__` with a fixed-size C-level array of attribute references, saving memory and preventing dynamic addition of arbitrary attributes.
