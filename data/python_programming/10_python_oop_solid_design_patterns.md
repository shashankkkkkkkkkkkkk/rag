# Python Object-Oriented Design: SOLID Principles, Data Modeling, and Pythonic Patterns

## 1. SOLID Principles in Python

Object-oriented design in Python blends classical **SOLID** architecture with Python's dynamic features (first-class functions, duck typing, and protocols).

### S — Single Responsibility Principle (SRP)
A class or module should have **one reason to change**. Mixing business logic, persistence, and formatting in a single class creates tight coupling.

```python
# Bad: Invoice calculates totals, saves to DB, and formats PDFs.
# Good: Separate responsibilities into focused collaborators.
from dataclasses import dataclass

@dataclass
class LineItem:
    name: str
    price: float
    qty: int = 1

class InvoiceCalculator:
    def total(self, items: list[LineItem]) -> float:
        return sum(item.price * item.qty for item in items)

class InvoiceRepository:
    def save(self, invoice_id: str, total: float) -> None:
        ...  # Persist to database
```

### O — Open/Closed Principle (OCP)
Software entities should be **open for extension, closed for modification**. In Python, you achieve this with **polymorphism**, **protocols**, or **registration dictionaries** rather than growing `if/elif` chains.

```python
from typing import Callable

DISCOUNTS: dict[str, Callable[[float], float]] = {}

def register_discount(tier: str):
    def decorator(fn: Callable[[float], float]):
        DISCOUNTS[tier] = fn
        return fn
    return decorator

@register_discount("vip")
def vip_discount(amount: float) -> float:
    return amount * 0.80

@register_discount("student")
def student_discount(amount: float) -> float:
    return amount * 0.90

def apply_discount(tier: str, amount: float) -> float:
    return DISCOUNTS.get(tier, lambda a: a)(amount)
```

### L — Liskov Substitution Principle (LSP)
Subtypes must be substitutable for their base types without breaking caller expectations. Classic violation: `Square(Rectangle)` where setting `width` mutates `height`. Similarly, a subclass method must not tighten preconditions (require extra arguments) or weaken postconditions (return `None` when the base type guarantees `str`).

### I — Interface Segregation Principle (ISP)
Clients should not be forced to depend on methods they do not use. Instead of one monolithic `StorageBackend` ABC with `read`, `write`, `delete`, and `list_keys`, define small, focused `Protocol`s (`Readable`, `Writable`) so read-only caches only implement `Readable`.

### D — Dependency Inversion Principle (DIP)
High-level business logic should depend on **abstractions** (like `Protocol` or `ABC`), not concrete low-level implementations. Inject dependencies via `__init__`:

```python
from typing import Protocol

class Notifier(Protocol):
    def send(self, user_id: str, message: str) -> None: ...

class OrderService:
    def __init__(self, notifier: Notifier) -> None:
        self._notifier = notifier  # Depends on abstraction, not SMTP/Twilio

    def complete_order(self, user_id: str) -> None:
        self._notifier.send(user_id, "Your order is confirmed.")
```

---

## 2. Composition Over Inheritance

Deep inheritance hierarchies suffer from the **fragile base class problem**: changing a parent method can silently break distant subclasses, and multiple inheritance introduces complex **MRO (Method Resolution Order)** interactions.

**Composition** models a *"has-a"* relationship by delegating work to injected helper objects, making behavior swappable at runtime and trivial to unit-test with fakes.

```python
class RetryPolicy:
    def __init__(self, max_attempts: int = 3) -> None:
        self.max_attempts = max_attempts

    def run(self, fn, *args, **kwargs):
        for attempt in range(1, self.max_attempts + 1):
            try:
                return fn(*args, **kwargs)
            except TimeoutError:
                if attempt == self.max_attempts:
                    raise

class HttpClient:
    def __init__(self, transport, retry_policy: RetryPolicy) -> None:
        self._transport = transport
        self._retry = retry_policy

    def get(self, url: str) -> bytes:
        return self._retry.run(self._transport.request, "GET", url)
```

Use inheritance only when there is a true *"is-a"* relationship and shared behavioral contract; prefer composition for code reuse.

---

## 3. Data Modeling: `dataclasses` vs `NamedTuple` vs Pydantic

Python offers three primary ways to define structured data containers, each with distinct trade-offs around mutability, memory, and runtime validation.

```python
from dataclasses import dataclass, field
from typing import NamedTuple

# 1. NamedTuple: immutable, tuple-backed, unpackable
class PointNT(NamedTuple):
    x: float
    y: float

# 2. dataclass: flexible, optional immutability & slots
@dataclass(frozen=True, slots=True)
class PointDC:
    x: float
    y: float
    tags: list[str] = field(default_factory=list, compare=False)
```

### Pydantic-Style Validation Pattern
Neither `NamedTuple` nor `dataclass` validates or coerces types at runtime (`PointDC("not_a_float", 2)` succeeds silently). Libraries like **Pydantic** (`BaseModel`) validate and coerce incoming untrusted data (JSON payloads, environment variables) at construction time. You can also add lightweight validation to a `dataclass` using `__post_init__`:

```python
@dataclass(frozen=True)
class Port:
    number: int

    def __post_init__(self) -> None:
        if not (1 <= self.number <= 65535):
            raise ValueError(f"Invalid TCP port: {self.number}")
```

### Comparison Table

| Feature | `typing.NamedTuple` | `@dataclass` | Pydantic `BaseModel` |
| :--- | :--- | :--- | :--- |
| **Underlying Type** | Subclass of `tuple` | Standard Python class | Metaclass-driven model |
| **Mutability** | Immutable | Mutable by default (`frozen=True` optional) | Mutable by default (`frozen=True` optional) |
| **Tuple Unpacking / Indexing** | Yes (`x, y = p`, `p[0]`) | No | No |
| **Memory Overhead** | Very low (no `__dict__`) | Medium (`slots=True` removes `__dict__`) | Higher (validation metadata) |
| **Runtime Type Validation** | None | None (manual in `__post_init__`) | Automatic validation & coercion |
| **JSON Serialization** | Manual (`_asdict()`) | `dataclasses.asdict()` | Built-in `.model_dump()` / `.model_dump_json()` |
| **Best Use Case** | Lightweight coordinates, DB rows | Internal domain objects & DTOs | API boundaries, config, untrusted input |

---

## 4. `ABC` vs `Protocol` (Nominal vs Structural Subtyping)

Python supports two ways to define interfaces for static type checkers (`mypy`, `pyright`) and runtime checks:

1. **`abc.ABC` (Nominal Subtyping)**: A class is only considered a subtype if it **explicitly inherits** from the ABC. Attempting to instantiate a subclass that misses an `@abstractmethod` raises `TypeError` immediately.
2. **`typing.Protocol` (Structural Subtyping / Static Duck Typing, PEP 544)**: A class satisfies the interface automatically if it implements the required methods and attributes—**no inheritance required**.

```python
from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable

# Nominal: requires explicit inheritance
class SerializerABC(ABC):
    @abstractmethod
    def dumps(self, obj: object) -> str: ...

# Structural: any object with .dumps(obj) -> str matches
@runtime_checkable
class SerializerProto(Protocol):
    def dumps(self, obj: object) -> str: ...

class CustomJson:
    def dumps(self, obj: object) -> str:
        return "{}"

def export(data: dict, ser: SerializerProto) -> str:
    return ser.dumps(data)

export({"a": 1}, CustomJson())  # Valid! CustomJson never imported SerializerProto
```

| Aspect | `abc.ABC` | `typing.Protocol` |
| :--- | :--- | :--- |
| **Subtyping Rule** | Nominal (explicit `class Foo(MyABC)`) | Structural (matching method/attribute signatures) |
| **Third-Party Classes** | Must wrap or register (`.register()`) | Works out of the box without modifying third-party code |
| **Instantiation Guard** | Blocks incomplete subclasses at runtime | Checked statically by type checker (no runtime instantiation guard) |
| **Shared Implementation** | Can provide concrete helper methods | Primarily for interface contracts |
| **`isinstance()` Support** | Built-in | Requires `@runtime_checkable` (checks method presence, not signatures) |

---

## 5. Pythonic Design Patterns

Many classical GoF (Gang of Four) patterns simplify dramatically in Python because functions and classes are first-class objects.

### 1. Factory Pattern (Function + Registry)
Instead of a verbose `AbstractFactory` class hierarchy, use a factory function backed by a dictionary or `match/case`:

```python
class LocalStorage:
    def save(self, key: str, data: bytes) -> None: ...

class S3Storage:
    def save(self, key: str, data: bytes) -> None: ...

_BACKENDS = {"local": LocalStorage, "s3": S3Storage}

def create_storage(kind: str):
    cls = _BACKENDS.get(kind)
    if cls is None:
        raise ValueError(f"Unknown storage backend: {kind!r}")
    return cls()
```

### 2. Strategy Pattern (First-Class Callables)
In Java or C++, the Strategy pattern wraps each algorithm in a class implementing a `Strategy` interface. In Python, simply pass a function (or any callable):

```python
from typing import Callable

def bubble_sort(data: list[int]) -> list[int]: ...
def quick_sort(data: list[int]) -> list[int]: ...

def process_numbers(nums: list[int], strategy: Callable[[list[int]], list[int]]) -> list[int]:
    return strategy(nums)
```

### 3. Observer Pattern (Event Bus with `weakref`)
Store subscriber callables and notify them when events occur. Using `weakref.WeakSet` (for bound objects) prevents memory leaks when subscribers are destroyed without explicitly unsubscribing:

```python
from collections import defaultdict
from typing import Callable, Any

class EventBus:
    def __init__(self) -> None:
        self._listeners: dict[str, list[Callable[[Any], None]]] = defaultdict(list)

    def subscribe(self, event: str, callback: Callable[[Any], None]) -> None:
        self._listeners[event].append(callback)

    def emit(self, event: str, payload: Any = None) -> None:
        for cb in list(self._listeners[event]):
            cb(payload)
```

### 4. Decorator Pattern (Functions and Wrappers)
Python's `@decorator` syntax is built-in for wrapping functions/classes with cross-cutting concerns (logging, caching, auth). Always use `@functools.wraps(fn)` to preserve `__name__`, `__doc__`, and `__wrapped__`:

```python
import functools
import time

def timed(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return fn(*args, **kwargs)
        finally:
            elapsed = time.perf_counter() - start
            print(f"{fn.__name__} took {elapsed:.4f}s")
    return wrapper
```

### 5. Singleton Pattern (Module-Level vs `__new__`)
Overriding `__new__` or writing a Singleton metaclass is rarely needed in Python—and often hurts unit testing. The **most Pythonic Singleton** is a **module-level instance** (Python caches imported modules in `sys.modules`, guaranteeing single initialization), or `@functools.cache` on a factory function:

```python
# config.py
class _Settings:
    def __init__(self) -> None:
        self.debug = False

settings = _Settings()  # Imported everywhere as `from config import settings`
```

---

## 6. Study Questions

1. **How does the Dependency Inversion Principle (DIP) improve unit testing in Python?**
   By having high-level classes accept a `Protocol` or `ABC` in `__init__` rather than instantiating concrete classes (like a real database or HTTP client) internally, tests can inject lightweight in-memory fakes or stubs without monkeypatching.

2. **Why is composition generally preferred over deep inheritance?**
   Inheritance tightly couples subclasses to parent implementation details (fragile base class problem) and complicates MRO in multiple inheritance. Composition delegates to injected objects, allowing behavior to be swapped at runtime and tested independently.

3. **When should you choose `@dataclass(frozen=True, slots=True)` over `typing.NamedTuple`?**
   Choose `@dataclass(frozen=True, slots=True)` when you want immutability and low memory overhead without tuple-unpacking semantics, or when you need `default_factory`, `__post_init__` validation, or inheritance—since `NamedTuple` subclasses `tuple` and behaves like a sequence in `isinstance` and unpacking.

4. **Why doesn't `@dataclass` validate types at runtime, and how does Pydantic differ?**
   Python type annotations on dataclasses are metadata only; `@dataclass` generates `__init__` without type checks for performance. Pydantic (`BaseModel`) inspects annotations at runtime to validate, parse, and coerce input values (e.g., `"42"` to `42`), raising `ValidationError` on invalid data.

5. **What is the key difference between `abc.ABC` and `typing.Protocol`?**
   `abc.ABC` uses nominal subtyping (subclasses must explicitly inherit from the ABC and are blocked from instantiation if abstract methods are missing). `typing.Protocol` uses structural subtyping (any class with matching method/attribute signatures satisfies the protocol without inheriting from it).

6. **What does `@runtime_checkable` on a `Protocol` actually verify during `isinstance(obj, MyProto)`?**
   It only checks whether the required method and attribute *names* exist on `obj` at runtime. It does **not** verify parameter types or return types—full signature checking is still done by static type checkers like `mypy` or `pyright`.

7. **Why is the GoF Strategy pattern usually implemented without classes in Python?**
   Because Python functions are first-class objects. Passing a function or callable directly (with a `Callable[...]` type hint) eliminates boilerplate single-method strategy classes.

8. **Why is a module-level instance preferred over a `__new__`-based Singleton class in Python?**
   Python executes a module once on first import and caches it in `sys.modules`, naturally providing a shared singleton instance without metaclass/`__new__` complexity, while still allowing tests to construct fresh instances of the underlying class when needed.
