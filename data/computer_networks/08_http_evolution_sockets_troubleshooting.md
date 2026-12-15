# Computer Networks: Application Protocols, Socket Programming, and Troubleshooting

## 1. HTTP Evolution: HTTP/1.1 → HTTP/2 → HTTP/3
| Feature | HTTP/1.1 | HTTP/2 | HTTP/3 |
| :--- | :--- | :--- | :--- |
| **Transport** | TCP | TCP (single connection) | **QUIC (over UDP)** |
| **Format** | Textual | Binary framing + HPACK header compression | Binary framing + QPACK |
| **Multiplexing** | No (pipelining broken; browsers open 6 TCP connections) | Yes (multiple streams on 1 TCP conn) | Yes (independent QUIC streams) |
| **Head-of-Line (HoL) Blocking** | Application + TCP HoL | **TCP HoL remains** (1 lost packet stalls all streams) | **Zero HoL blocking** across streams |
| **Connection Setup** | TCP (1 RTT) + TLS 1.3 (1 RTT) = 2 RTT | 2 RTT | **1 RTT** (0-RTT on resumption) |

### RESTful Caching & Headers
- **`Cache-Control: max-age=3600, public`**: Browser/CDN caching.
- **`ETag` / `If-None-Match`**: Conditional validation returning `304 Not Modified` without resending the body.
- **`CORS` (Cross-Origin Resource Sharing)**: Browser security headers (`Access-Control-Allow-Origin`) controlling cross-origin API calls, with `OPTIONS` preflight requests for non-simple requests.

---

## 2. Email & Remote Access Protocols
- **SMTP (Port 25 / 587)**: Push protocol used to *send* mail between servers and clients.
- **IMAP (Port 143 / 993)** vs **POP3 (Port 110 / 995)**: Pull protocols to *retrieve* mail; IMAP syncs folders/state across devices on the server, while POP3 downloads and typically deletes from server.
- **SSH (Port 22)**: Encrypted remote shell, port forwarding/tunneling, and SFTP/SCP file transfer.

---

## 3. Socket Programming Lifecycle (TCP Server & Client)
```
Server: socket() -> bind(ip, port) -> listen(backlog) -> accept() -> recv()/send() -> close()
Client: socket() --------------------------------------> connect() -> send()/recv() -> close()
```
- **`socket()`**: Allocates a file descriptor (`AF_INET`, `SOCK_STREAM` for TCP or `SOCK_DGRAM` for UDP).
- **`bind()`**: Associates the socket with a local IP and port (`0.0.0.0` listens on all interfaces).
- **`listen()`**: Marks socket as passive and sets the accept backlog queue size.
- **`accept()`**: Blocks until a client completes the TCP 3-way handshake, returning a *new* connected socket fd per client.
- **`SO_REUSEADDR`**: Allows a restarting server to bind immediately to a port that still has old sockets in `TIME_WAIT`.

---

## 4. Network Troubleshooting Toolkit
1. **`ping <host>`**: Tests L3 IP reachability and RTT via ICMP Echo.
2. **`traceroute` / `tracert`**: Reveals hop-by-hop path and where packets drop.
3. **`dig` / `nslookup`**: Queries DNS records (`dig +trace example.com`) to diagnose resolution failures.
4. **`curl -v https://...`**: Inspects DNS, TCP connect, TLS handshake, HTTP headers, and status codes.
5. **`ss -tulnp` / `netstat`**: Lists listening TCP/UDP ports and owning processes.
6. **`tcpdump` / Wireshark**: Captures raw packets to inspect retransmissions, resets, and malformed headers.

---

## 5. Study Questions
1. **Why does HTTP/3 eliminate the Head-of-Line blocking problem present in HTTP/2?**
   HTTP/2 multiplexes all streams over a single TCP connection, so one lost TCP packet stalls every stream; HTTP/3 runs over QUIC (UDP), where packet loss only stalls the affected stream.
2. **In TCP socket programming, what does `accept()` return?**
   A new file descriptor dedicated to that specific client connection, while the original listening socket continues accepting other clients.
3. **Why is `SO_REUSEADDR` commonly set on TCP servers?**
   It allows the server to rebind to its port immediately after a restart even if previous connections are still in the `TIME_WAIT` state.
