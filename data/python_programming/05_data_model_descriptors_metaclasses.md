# Python Programming: Descriptors, Metaclasses, Context Managers, and Magic Methods

## 1. The Data Model & Dunder (Magic) Methods
Python's object model lets user-defined classes integrate seamlessly with built-in syntax (`len()`, `+`, `[]`, `for`, `with`, `==`).

### Representation & Comparison
- **`__repr__(self)`**: Unambiguous developer representation (`Course(code='CS101')`); used in REPL and debugging.
- **`__str__(self)`**: Human-readable string used by `print()` and `str()`. Falls back to `__repr__` if `__str__` is undefined.
- **`__eq__` and `__hash__`**: If you define `__eq__` on a mutable class, Python sets `__hash__ = None` (making it unhashable, so it cannot be placed in a `set` or used as a `dict` key). Immutable value objects should implement both consistently: if `a == b`, then `hash(a) == hash(b)`.

### Container & Indexing Protocol
- **`__len__(self)`**: Enables `len(obj)` and truthiness fallback (empty = `False`).
- **`__getitem__(self, key)`**: Supports both integer indexing (`obj[0]`) and slicing (`obj[1:4]` where `key` is a `slice` object).
- **`__contains__(self, item)`**: Powers the `in` operator ($O(1)$ for sets/dicts, $O(n)$ for lists).

---

## 2. Custom Context Managers (`__enter__`, `__exit__`, `@contextmanager`)
Context managers guarantee deterministic setup and teardown (even when exceptions occur).

### Class-Based Context Manager
```python
import time

class Timer:
    def __enter__(self):
        self.start = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.elapsed = time.perf_counter() - self.start
        print(f"Elapsed: {self.elapsed:.4f}s")
        return False  # Returning True suppresses the exception; False propagates it
```

### Generator-Based (`contextlib.contextmanager`)
```python
from contextlib import contextmanager

@contextmanager
def managed_resource(name: str):
    res = acquire(name)
    try:
        yield res
    finally:
        release(res)
```
Use `contextlib.ExitStack` when managing a dynamic number of context managers at runtime.

---

## 3. Descriptors (How `@property`, Methods, and ORMs Work)
A **descriptor** is any object implementing `__get__`, `__set__`, or `__delete__`. Descriptors power `@property`, `@classmethod`, `@staticmethod`, and ORM fields (SQLAlchemy, Django).
- **Data Descriptor**: Defines `__get__` AND `__set__` (or `__delete__`). Takes precedence over the instance's `__dict__`.
- **Non-Data Descriptor**: Defines only `__get__` (e.g., regular functions/methods). Instance `__dict__` entries shadow it.

```python
class PositiveFloat:
    def __set_name__(self, owner, name):
        self.private_name = f"_{name}"

    def __get__(self, instance, owner=None):
        if instance is None:
            return self
        return getattr(instance, self.private_name)

    def __set__(self, instance, value):
        if value < 0:
            raise ValueError(f"{self.private_name[1:]} must be non-negative")
        setattr(instance, self.private_name, float(value))

class Product:
    price = PositiveFloat()
    def __init__(self, price: float):
        self.price = price
```

---

## 4. Metaclasses & `__init_subclass__`
In Python, classes themselves are objects—instances of `type`.
- **When to use `__init_subclass__`** (Python 3.6+): Most use cases (auto-registering plugins, enforcing subclass attributes) are much cleaner with `__init_subclass__` than a custom metaclass:
  ```python
  class PluginBase:
      registry: dict[str, type["PluginBase"]] = {}

      def __init_subclass__(cls, name: str, **kwargs):
          super().__init_subclass__(**kwargs)
          PluginBase.registry[name] = cls
  ```
- **Metaclass (`class Meta(type):`)**: Intercepts class creation via `__new__(mcs, name, bases, namespace)` and `__init__`; reserved for framework-level magic (like `Enum`, `ABCMeta`, Pydantic).

---

## 5. Abstract Base Classes (`abc`) vs `Protocol`
- **`abc.ABC` + `@abstractmethod`**: Nominal typing—subclasses must explicitly inherit from the ABC and implement all abstract methods, or instantiation raises `TypeError`.
- **`typing.Protocol`**: Structural typing (static duck typing)—any class with matching method signatures satisfies the protocol without inheriting from it.

---

## 6. Study Questions
1. **What happens if a class defines `__eq__` without `__hash__`?**
   Python automatically sets `__hash__ = None`, making instances unhashable so they raise `TypeError` if inserted into a `set` or used as `dict` keys.
2. **What is the difference between a data descriptor and a non-data descriptor?**
   A data descriptor implements `__set__` or `__delete__` in addition to `__get__`, giving it higher lookup priority than the instance `__dict__`; a non-data descriptor only implements `__get__`.
3. **What does returning `True` from `__exit__` do?**
   It suppresses any exception raised inside the `with` block so execution continues normally after the `with` block.
