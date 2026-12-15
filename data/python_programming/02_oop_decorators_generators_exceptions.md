# Python Programming: OOP, Decorators, Generators, and Exceptions

## 1. Object-Oriented Programming (OOP) in Python
Everything in Python is an object. Classes define blueprints for objects.
```python
class BankAccount:
    bank_name = "EduBank"  # Class attribute

    def __init__(self, owner: str, balance: float = 0.0):
        self.owner = owner        # Instance attribute
        self._balance = balance   # Protected convention

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Amount must be positive")
        self._balance += amount

    @property
    def balance(self) -> float:
        return self._balance
```

### Core OOP Concepts
- **Encapsulation**: Naming conventions (`_protected`, `__private` with name mangling) and `@property` getters/setters.
- **Inheritance**: `class SavingsAccount(BankAccount):` inherits attributes and methods; `super().__init__(...)` calls the parent constructor.
- **Method Resolution Order (MRO)**: In multiple inheritance, Python uses **C3 linearization** (`ClassName.__mro__`) to determine lookup order.
- **Polymorphism & Duck Typing**: "If it walks like a duck and quacks like a duck..." — objects are used based on the methods they support rather than strict inheritance hierarchies.
- **Dunder (Magic) Methods**: `__str__`, `__repr__`, `__len__`, `__eq__`, `__lt__`, `__iter__`, `__enter__`/`__exit__`.

### `@classmethod` vs `@staticmethod`
- **`@classmethod`**: Receives `cls` as first argument; can access/modify class state and serve as alternative constructors.
- **`@staticmethod`**: Receives neither `self` nor `cls`; acts as a utility function namespaced inside the class.

---

## 2. Exception Handling and Context Managers
### `try / except / else / finally`
```python
try:
    value = int(input_str)
except ValueError as e:
    print(f"Invalid number: {e}")
else:
    print("Conversion succeeded:", value)
finally:
    print("Always executes for cleanup")
```
- `else` runs only if no exception occurred in `try`.
- `finally` always runs, even if an exception was raised or a `return` occurred.

### Context Managers (`with` statement)
Guarantees resource cleanup (like closing files or database connections) even when errors occur:
```python
with open("data.txt", "r", encoding="utf-8") as f:
    content = f.read()
```

---

## 3. Iterators, Generators, and Decorators
### Iterators & Generators
- An **iterator** implements `__iter__()` and `__next__()`.
- A **generator** is a function that uses `yield` to produce a sequence of values lazily, pausing its state between yields:
```python
def fibonacci(limit: int):
    a, b = 0, 1
    while a < limit:
        yield a
        a, b = b, a + b
```

### Decorators
A decorator wraps a function or class to extend its behavior without modifying its source code:
```python
import functools

def log_call(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper
```

---

## 4. Modules, Packages, and Virtual Environments
- **Module**: Any `.py` file.
- **Package**: A directory containing Python modules (and optionally `__init__.py`).
- **Virtual Environments (`venv`)**: Isolated Python environments (`python -m venv .venv`) that prevent dependency conflicts between projects.
- **`if __name__ == "__main__":`**: Ensures code runs only when the file is executed directly, not when imported as a module.

---

## 5. Concurrency Overview & the GIL
- **GIL (Global Interpreter Lock)**: In standard CPython, a mutex ensures only one thread executes Python bytecode at a time.
- **`threading`**: Useful for **I/O-bound** tasks (network requests, file I/O).
- **`multiprocessing`**: Uses separate OS processes, bypassing the GIL for **CPU-bound** tasks.
- **`asyncio`**: Single-threaded cooperative multitasking using `async`/`await` for high-concurrency I/O.

---

## 6. Study Questions
1. **What is the purpose of `yield` in Python?**
   `yield` turns a function into a generator, producing values one at a time lazily and saving memory compared to returning a full list.
2. **When should you use `threading` vs `multiprocessing`?**
   Use `threading` (or `asyncio`) for I/O-bound workloads and `multiprocessing` for CPU-bound workloads due to the GIL in CPython.
3. **Why use `@functools.wraps` when writing a decorator?**
   It preserves the wrapped function's metadata (`__name__`, `__doc__`, `__annotations__`).
