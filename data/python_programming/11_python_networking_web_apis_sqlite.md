# Python Networking, Web APIs (WSGI/ASGI), SQLite, and Subprocess Security

## 1. Standard Library Networking (`socket`, `urllib`, `http.server`)

Python's standard library provides low-level OS socket bindings and high-level HTTP utilities without external dependencies.

### TCP vs UDP with `socket`
- **TCP (`socket.SOCK_STREAM`)**: Connection-oriented, reliable, ordered byte stream. Because TCP is a **stream** (not message-framed), a single `recv(4096)` call is not guaranteed to return all bytes sent by one `send()`—you must loop until the expected length or delimiter arrives, and always use `sendall()` instead of `send()`.
- **UDP (`socket.SOCK_DGRAM`)**: Connectionless, unreliable datagrams with preserved message boundaries; used for DNS, metrics, telemetry, and real-time gaming.

```python
import socket

# Minimal TCP echo server using context managers
def run_tcp_server(host: str = "127.0.0.1", port: int = 9000) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((host, port))
        srv.listen(16)
        conn, addr = srv.accept()
        with conn:
            while (chunk := conn.recv(4096)):
                conn.sendall(chunk)
```

```python
# Minimal UDP client
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
    sock.settimeout(2.0)
    sock.sendto(b"ping", ("127.0.0.1", 9001))
    data, server_addr = sock.recvfrom(1024)
```

### HTTP Clients with `urllib.request` and `http.server`
For simple scripts without `requests` or `httpx`, `urllib.request` handles HTTP/HTTPS requests. Always specify a `timeout` so a stalled peer cannot hang your process indefinitely:

```python
import json
import urllib.request
import urllib.error

req = urllib.request.Request(
    "https://api.example.com/items",
    data=json.dumps({"name": "widget"}).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST",
)

try:
    with urllib.request.urlopen(req, timeout=5.0) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
except urllib.error.HTTPError as exc:
    print(f"HTTP {exc.code}: {exc.reason}")
except urllib.error.URLError as exc:
    print(f"Network error: {exc.reason}")
```

`http.server` (`ThreadingHTTPServer`, `SimpleHTTPRequestHandler`) is handy for local static file serving or unit-test mock servers, but **never use it in production**—it lacks hardened request parsing, worker management, and TLS termination.

---

## 2. WSGI vs ASGI and FastAPI Fundamentals

Python web frameworks communicate with web servers (Gunicorn, Uvicorn) through standardized Python interfaces.

### WSGI (Web Server Gateway Interface, PEP 3333)
WSGI is **synchronous** and request-response only. A WSGI application is a callable taking `(environ, start_response)` and returning an iterable of `bytes`:

```python
def wsgi_app(environ, start_response):
    start_response("200 OK", [("Content-Type", "text/plain")])
    return [b"Hello from WSGI"]
```

Frameworks like **Flask** and traditional **Django** views use WSGI. Each request ties up a worker thread or process until completion, making WSGI poorly suited for WebSockets, Server-Sent Events (SSE), or thousands of concurrent idle connections.

### ASGI (Asynchronous Server Gateway Interface)
ASGI is the **async** successor to WSGI. An ASGI app is an `async` callable accepting `(scope, receive, send)`:

```python
async def asgi_app(scope, receive, send):
    assert scope["type"] == "http"
    await send({
        "type": "http.response.start",
        "status": 200,
        "headers": [(b"content-type", b"text/plain")],
    })
    await send({"type": "http.response.body", "body": b"Hello from ASGI"})
```

| Feature | WSGI | ASGI |
| :--- | :--- | :--- |
| **Execution Model** | Synchronous (blocking per thread/worker) | Asynchronous (`async`/`await` event loop) |
| **Protocols Supported** | HTTP/1.x only | HTTP/1.x, HTTP/2, WebSockets, SSE, lifespan events |
| **Typical Servers** | Gunicorn, uWSGI, Waitress | Uvicorn, Hypercorn, Daphne |
| **Typical Frameworks** | Flask, sync Django | FastAPI, Starlette, Litestar, async Django |
| **High-Concurrency I/O** | Requires many threads/processes | Single event loop handles thousands of connections |

### FastAPI Fundamentals
FastAPI builds on **Starlette** (ASGI) and **Pydantic** (validation/OpenAPI):
- **Automatic Validation & Serialization**: Type hints + Pydantic models validate request bodies, query params, and response schemas automatically.
- **Dependency Injection (`Depends`)**: Reusable dependencies for auth, DB sessions, and config—supporting `yield` for setup/teardown.
- **`async def` vs `def` Routes**: FastAPI runs `async def` routes directly on the event loop (never call blocking I/O like `time.sleep()` or sync `requests.get()` inside `async def`, as it freezes all concurrent requests!). Plain `def` routes are automatically offloaded to AnyIO's worker threadpool.

```python
from fastapi import FastAPI, Depends
from pydantic import BaseModel

app = FastAPI()

class ItemIn(BaseModel):
    name: str
    price: float

def get_db():
    db = ...  # acquire session
    try:
        yield db
    finally:
        ...   # release session

@app.post("/items", status_code=201)
async def create_item(item: ItemIn, db=Depends(get_db)):
    return {"created": item.name, "price": item.price}
```

---

## 3. SQLite (`sqlite3`): Parameterized Queries and Transactions

Python ships with `sqlite3`, an embedded ACID-compliant SQL database. Two critical rules govern safe, bug-free `sqlite3` code: **parameterized queries** and **proper resource management**.

### Preventing SQL Injection with Parameterized Queries
**Never** interpolate user input into SQL strings using f-strings, `%`, or `.format()`. Always pass parameters separately so the SQLite engine binds them as literal values, never executable SQL:

```python
import sqlite3

# VULNERABLE to SQL injection:
# cursor.execute(f"SELECT * FROM users WHERE username = '{username}'")

# SAFE: Positional (?) and named (:name) placeholders
conn = sqlite3.connect("app.db")
cur = conn.cursor()

cur.execute("SELECT id, email FROM users WHERE username = ?", (username,))
cur.execute(
    "INSERT INTO users (username, role) VALUES (:user, :role)",
    {"user": "alice", "role": "editor"},
)
```

> **Note:** Parameterization only works for SQL **values**, not table or column identifiers. If you must select a dynamic column or sort order, validate it against an explicit allowlist (`ALLOWED_COLS = {"name", "created_at"}`).

### Context Managers for Transactions (and the Close Gotcha!)
Using `with conn:` wraps operations in a transaction—it **commits** on normal exit and **rolls back** if an exception is raised. However, **`with conn:` does NOT close the connection!** Use `contextlib.closing()` or a `try/finally` block to avoid leaking file descriptors:

```python
from contextlib import closing
import sqlite3

with closing(sqlite3.connect("app.db")) as conn:
    conn.row_factory = sqlite3.Row  # Access columns by name: row["email"]
    conn.execute("PRAGMA journal_mode=WAL;")  # Better concurrent read/write
    with conn:  # Transaction: auto-commit or auto-rollback
        conn.execute(
            "UPDATE accounts SET balance = balance - ? WHERE id = ?",
            (100, 1),
        )
        conn.execute(
            "UPDATE accounts SET balance = balance + ? WHERE id = ?",
            (100, 2),
        )
```

---

## 4. Subprocess Security (`shell=False`)

When invoking external programs from Python, always use `subprocess.run()` with **`shell=False`** (the default) and pass arguments as a **list of strings**.

### Why `shell=True` Is Dangerous
Setting `shell=True` spawns `/bin/sh -c` (or `cmd.exe`), allowing shell metacharacters (`;`, `&&`, `|`, `` ` ``, `$(...)`) in untrusted input to execute arbitrary OS commands (**Command Injection**):

```python
import subprocess

# VULNERABLE if filename = "foo.txt; rm -rf /"
# subprocess.run(f"wc -l {filename}", shell=True)

# SAFE: OS executes 'wc' directly with filename as a single literal argv[2]
result = subprocess.run(
    ["wc", "-l", filename],
    shell=False,
    capture_output=True,
    text=True,
    check=True,     # Raises CalledProcessError on non-zero exit code
    timeout=10,     # Prevents hung child processes
)
print(result.stdout)
```

### Safe Command Parsing Helpers
- **`shlex.split(cmd_str)`**: Splits a trusted shell-like command string into an `argv` list for `shell=False`.
- **`shlex.quote(arg)`**: Escapes a string for POSIX shells if you ever must construct a shell command string (e.g., over SSH), though passing an argument list with `shell=False` is always preferred locally.
- **Avoid `os.system()` and `os.popen()`**: Both invoke a shell unconditionally and lack structured return codes, timeouts, and stream capture.

---

## 5. Study Questions

1. **Why must a TCP server call `conn.recv()` in a loop and prefer `conn.sendall()` over `conn.send()`?**
   TCP is an unframed byte stream, not a message protocol. `recv(4096)` may return fewer bytes than the peer sent in a single OS packet, and `send()` may transmit only part of the buffer under backpressure—`sendall()` loops until all bytes are transmitted or an error occurs.

2. **What is the difference between `urllib.error.HTTPError` and `urllib.error.URLError`?**
   `HTTPError` (a subclass of `URLError`) occurs when the server responded with an HTTP error status code (e.g., 404 or 500) and still has a readable response body. `URLError` indicates a lower-level transport failure such as DNS resolution failure, connection refused, or timeout.

3. **Why does calling `time.sleep()` or `requests.get()` inside a FastAPI `async def` route hurt concurrency?**
   `async def` routes run directly on the single-threaded ASGI event loop. A synchronous blocking call freezes the entire event loop, preventing all other concurrent requests from making progress until it finishes. (FastAPI offloads plain `def` routes to a threadpool automatically.)

4. **What can ASGI do that WSGI cannot?**
   ASGI supports asynchronous `await`-based I/O, bidirectional streaming protocols like WebSockets, HTTP/2, Server-Sent Events (SSE), and application lifespan events (`startup`/`shutdown`), whereas WSGI is strictly synchronous HTTP/1.x request-response.

5. **How do parameterized queries in `sqlite3` prevent SQL injection?**
   Placeholders (`?` or `:name`) separate the SQL command structure from data values. SQLite compiles the query first and binds parameter values strictly as literals, so characters like `'`, `;`, or `--` inside user input can never alter the SQL syntax.

6. **What is the common resource-leak mistake when using `with sqlite3.connect(...) as conn:`?**
   `with conn:` only manages the **transaction** (committing on success or rolling back on exception); it does **not** close the database connection. You should wrap `sqlite3.connect(...)` in `contextlib.closing()` or call `conn.close()` in a `finally` block.

7. **Why is `subprocess.run(["ls", user_path], shell=False)` safe against command injection even if `user_path` contains `; rm -rf /`?**
   With `shell=False`, Python invokes `execve` / `CreateProcess` directly without a shell interpreter. The entire `user_path` string is passed as a single literal argument (`argv[1]`) to `ls`, so shell metacharacters are never parsed.

8. **When is `http.server` appropriate to use, and why should it not be used in production?**
   `http.server` is useful for quick local file sharing or unit-test fixtures, but it is not hardened against malicious HTTP requests, lacks robust concurrency/process supervision, and is not designed for production traffic.
