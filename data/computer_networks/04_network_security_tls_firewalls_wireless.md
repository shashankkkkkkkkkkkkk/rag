# Computer Networks: Network Security, TLS, Firewalls, Load Balancing, and Modern Protocols

## 1. Cryptography & TLS (Transport Layer Security)
### Symmetric vs Asymmetric Cryptography
- **Symmetric (AES, ChaCha20)**: Same key encrypts and decrypts. Very fast, used for bulk data encryption.
- **Asymmetric (RSA, ECDHE)**: Public key encrypts/verifies; private key decrypts/signs. Used for key exchange and authentication.
- **Hashing (SHA-256)**: One-way fixed-size digest for integrity verification.
- **Digital Signatures & PKI**: A Certificate Authority (CA) signs a server's public key in an **X.509 certificate** so clients can verify identity.

### TLS 1.3 Handshake (1-RTT)
1. Client sends `ClientHello` (supported cipher suites + ECDHE key share).
2. Server responds with `ServerHello` (chosen cipher + key share), encrypted `Certificate`, `CertificateVerify`, and `Finished`.
3. Client verifies certificate, derives session keys, and sends `Finished` + encrypted HTTP request!
*(TLS 1.3 removed insecure algorithms like RC4, SHA-1, RSA key transport, and reduced handshake latency from 2-RTT to 1-RTT.)*

---

## 2. Firewalls, VPNs, and VLANs
- **Stateless Firewall**: Filters packets individually using 5-tuple rules (`src IP, dst IP, src port, dst port, protocol`).
- **Stateful Firewall**: Tracks active connection states (e.g., TCP handshake, established sessions).
- **WAF (Web Application Firewall)**: Layer 7 inspection blocking SQL injection, XSS, and malformed HTTP requests.
- **VLAN (802.1Q)**: Logically segments a single physical switch into multiple isolated broadcast domains using a 4-byte VLAN tag.
- **VPN**: Encapsulates and encrypts traffic over untrusted networks (e.g., IPsec, WireGuard).

---

## 3. Load Balancing, CDN, and Modern Protocols
### Load Balancing: L4 vs L7
- **Layer 4 (Transport)**: Routes based on IP/TCP/UDP ports without inspecting payload (ultra-fast, e.g., IPVS/NLB).
- **Layer 7 (Application)**: Inspects HTTP headers, cookies, URL paths (`/api`, `/static`) and terminates TLS (e.g., NGINX, Envoy, ALB).
- **Algorithms**: Round Robin, Least Connections, Consistent Hashing (minimizes cache remapping when backends scale).

### CDN & Anycast
- **CDN (Content Delivery Network)**: Caches static/edge content geographically close to users, reducing RTT and origin load.
- **Anycast**: Multiple edge servers share the *same* IP address; BGP routes clients to the topologically nearest edge location.

### WebSockets vs HTTP Polling vs gRPC
- **WebSockets (`ws://` / `wss://`)**: Upgrades an HTTP connection to a full-duplex, persistent bidirectional TCP channel (chat, live dashboards).
- **gRPC**: High-performance RPC framework over **HTTP/2** using **Protocol Buffers (Protobuf)** binary serialization and bidirectional streaming.

---

## 4. Study Questions
1. **Why does TLS use both asymmetric and symmetric encryption?**
   Asymmetric cryptography securely authenticates the server and exchanges a shared secret, while symmetric cryptography (AES/ChaCha20) encrypts the actual data stream much faster.
2. **What is the difference between a Layer 4 and Layer 7 load balancer?**
   L4 routes packets based on IP/port without reading application data; L7 terminates the connection and routes based on HTTP paths, headers, or cookies.
