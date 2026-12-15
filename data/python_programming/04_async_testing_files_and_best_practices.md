# Python Programming: Asyncio, Testing, File Formats, and Common Pitfalls

## 1. Asynchronous Programming (`asyncio`)
`asyncio` provides single-threaded cooperative concurrency using an **event loop**, ideal for high-throughput I/O (HTTP clients, WebSockets, database pools).
```python
import asyncio

async def fetch_topic(name: str) -> str:
    await asyncio.sleep(0.1)  # Non-blocking I/O yield
    return f"Loaded {name}"

async def main() -> None:
    results = await asyncio.gather(
        fetch_topic("C"),
        fetch_topic("DBMS"),
        fetch_topic("OS"),
    )
    print(results)

asyncio.run(main())
```
- **`async def`**: Defines a coroutine function.
- **`await`**: Suspends the current coroutine until the awaitable completes, letting the event loop run other tasks.
- **Blocking pitfall**: Calling `time.sleep()` or synchronous `requests.get()` inside an `async` function blocks the entire event loop. Use `asyncio.sleep()`, `httpx.AsyncClient`, or `asyncio.to_thread()` for blocking calls.

---

## 2. Testing with `pytest`
`pytest` is the standard Python testing framework:
- **Test discovery**: Files named `test_*.py`, functions named `test_*`.
- **Assertions**: Plain `assert actual == expected` with detailed failure introspection.
- **Fixtures (`@pytest.fixture`)**: Reusable setup/teardown dependencies injected by parameter name.
- **Parametrization**:
  ```python
  import pytest

  @pytest.mark.parametrize("n,expected", [(0, 1), (1, 1), (5, 120)])
  def test_factorial(n, expected):
      assert factorial(n) == expected
  ```
- **Mocking (`unittest.mock` / `monkeypatch`)**: Replaces external APIs or clocks during unit tests.

---

## 3. Modern File & Data Handling
- **`pathlib.Path`**: Object-oriented, cross-platform paths (`Path("data") / "dbms" / "notes.md"`).
- **`json`**: `json.loads()` / `json.dumps()` for strings; `json.load()` / `json.dump()` for file streams.
- **`csv`**: `csv.DictReader` / `csv.DictWriter` for tabular data.

---

## 4. Classic Python Gotchas & How to Avoid Them
1. **Mutable Default Arguments**:
   ```python
   # BAD: def add_item(x, items=[]): items.append(x); return items
   # GOOD:
   def add_item(x, items=None):
       if items is None:
           items = []
       items.append(x)
       return items
   ```
2. **Late Binding in Closures**:
   ```python
   # BAD: funcs = [lambda: i for i in range(3)]  -> all return 2!
   # GOOD:
   funcs = [lambda i=i: i for i in range(3)]     # binds current i
   ```
3. **Modifying a List While Iterating**:
   Iterating over `items` while calling `items.remove()` skips elements. Iterate over a copy (`items[:]`) or build a new list with a comprehension.
4. **Bare `except:`**:
   Catches `KeyboardInterrupt` and `SystemExit`. Always catch specific exceptions or `except Exception as e:`.

---

## 5. Study Questions
1. **What happens if you call a blocking synchronous function inside an `async def` coroutine?**
   It blocks the single-threaded event loop, preventing all other concurrent tasks from making progress until it finishes.
2. **Why do closures inside a `for` loop often return the final loop value?**
   Because Python closures capture variables by reference (late binding), looking up the variable's value when the closure is called rather than when it was defined.
