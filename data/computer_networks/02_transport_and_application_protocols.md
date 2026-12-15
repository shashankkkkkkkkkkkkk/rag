# Computer Networks: Transport Layer (TCP/UDP) and Application Protocols

## 1. Transport Layer: TCP vs UDP
Ports (16-bit integers `0–65535`) identify specific processes on a host (e.g., `80` HTTP, `443` HTTPS, `22` SSH, `53` DNS).

| Feature | TCP (Transmission Control Protocol) | UDP (User Datagram Protocol) |
| :--- | :--- | :--- |
| **Connection** | Connection-oriented (3-way handshake) | Connectionless |
| **Reliability** | Reliable (ACKs, retransmissions, checksums) | Best-effort (no ACKs or retries) |
| **Ordering** | Guaranteed in-order byte stream | No ordering guarantee |
| **Flow / Congestion Control** | Yes (sliding window, AIMD) | No |
| **Header Size** | 20–60 bytes | 8 bytes |
| **Use Cases** | Web (HTTP/HTTPS), SSH, Email, File Transfer | DNS queries, VoIP, Video streaming, Gaming |

### TCP 3-Way Handshake (Connection Establishment)
1. **SYN**: Client sends `SYN(seq=x)`.
2. **SYN-ACK**: Server responds `SYN(seq=y), ACK(x+1)`.
3. **ACK**: Client sends `ACK(y+1)`.

### TCP Connection Termination (4-Way)
`FIN` -> `ACK` -> `FIN` -> `ACK` (followed by `TIME_WAIT` state to handle delayed packets).

### Flow Control vs Congestion Control
- **Flow Control**: Protects the *receiver* from being overwhelmed using the advertised **Receive Window (`rwnd`)**.
- **Congestion Control**: Protects the *network* from congestion using **Congestion Window (`cwnd`)** via Slow Start, Congestion Avoidance, Fast Retransmit, and Fast Recovery.

---

## 2. Application Layer Protocols
### DNS (Domain Name System)
Translates human-readable hostnames (`example.com`) into IP addresses via a hierarchy:
`Stub Resolver -> Recursive Resolver -> Root Server (.) -> TLD Server (.com) -> Authoritative Name Server`.
Common records: `A` (IPv4), `AAAA` (IPv6), `CNAME` (alias), `MX` (mail), `TXT` (verification/SPF).

### HTTP & HTTPS
- **HTTP**: Stateless request-response protocol (`GET`, `POST`, `PUT`, `DELETE`, `PATCH`).
  - Status codes: `2xx` Success (`200 OK`, `201 Created`), `3xx` Redirect (`301`, `302`), `4xx` Client Error (`400`, `401`, `403`, `404`), `5xx` Server Error (`500`, `502`, `503`).
- **HTTPS**: HTTP over **TLS (Transport Layer Security)**, providing encryption, integrity, and server authentication via X.509 certificates.
- **HTTP/2 & HTTP/3**: HTTP/2 adds multiplexing over a single TCP connection; HTTP/3 runs over **QUIC** (UDP-based) to eliminate TCP head-of-line blocking.

### DHCP (Dynamic Host Configuration Protocol)
Automatically assigns IP address, subnet mask, default gateway, and DNS server via **DORA** (`Discover`, `Offer`, `Request`, `Acknowledge`).

---

## 3. Study Questions
1. **Why does TCP use a 3-way handshake instead of a 2-way handshake?**
   Both sides must synchronize initial sequence numbers (`ISN`) and confirm that both send and receive paths are operational before exchanging data.
2. **What is the difference between flow control and congestion control in TCP?**
   Flow control prevents a fast sender from overflowing a slow receiver's buffer (`rwnd`), whereas congestion control prevents the sender from overloading intermediate network routers (`cwnd`).
