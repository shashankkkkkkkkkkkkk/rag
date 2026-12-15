# Computer Networks: DNS, DNSSEC, CDN, TLS 1.3, PKI, Zero Trust, and DDoS Mitigation

## 1. DNS Packet Structure, Record Types, and Encrypted DNS

### DNS Message Format (UDP/TCP Port 53)
Every DNS query and response shares a **12-byte fixed header** followed by four variable-length sections:
```
+---------------------------------------------------------------+
|        Transaction ID (16 bits)       |     Flags (16 bits)   |
+---------------------------------------------------------------+
|     QDCOUNT (Questions, 16 bits)      |  ANCOUNT (Answers)    |
+---------------------------------------------------------------+
|     NSCOUNT (Authority RRs)           |  ARCOUNT (Additional) |
+---------------------------------------------------------------+
| Question Section (QNAME, QTYPE, QCLASS)                       |
| Answer Section (Resource Records: Name, Type, TTL, RDATA)     |
| Authority Section (NS records for delegation)                 |
| Additional Section (Glue A/AAAA records, OPT EDNS0 record)    |
+---------------------------------------------------------------+
```
- **Flags (16 bits)**:
  - `QR` (1 bit): `0` = Query, `1` = Response.
  - `AA` (Authoritative Answer): `1` if the responder owns the zone.
  - `TC` (Truncated): `1` if the UDP response exceeded 512 bytes (or EDNS0 buffer) and the client must retry over **TCP port 53**.
  - `RD` / `RA`: Recursion Desired / Recursion Available.
  - `RCODE` (4 bits): `0` = `NOERROR`, `2` = `SERVFAIL`, `3` = `NXDOMAIN` (domain does not exist).
- **DNS Name Compression**: Repeated domain names in answers use a 2-byte pointer whose top two bits are `11` (`0xC0`), pointing to the byte offset of the earlier occurrence in the packet.
- **EDNS0 (OPT pseudo-record)**: Extends UDP DNS payloads from 512 bytes up to 1,232–4,096 bytes (critical for DNSSEC signatures).

### Essential DNS Resource Records
| Record | Purpose | Example |
| :--- | :--- | :--- |
| **`A` / `AAAA`** | Maps hostname to IPv4 (32-bit) / IPv6 (128-bit) address | `api.example.com -> 93.184.216.34` |
| **`CNAME`** | Canonical Name alias (cannot coexist with other records at zone apex) | `www.example.com -> example.com` |
| **`NS`** | Delegates a zone to authoritative name servers | `example.com -> ns1.dnsprovider.net` |
| **`MX`** | Mail exchanger with priority (lower = preferred) | `10 mail1.example.com` |
| **`TXT`** | Arbitrary text used for SPF, DKIM, DMARC, domain verification | `"v=spf1 include:_spf.google.com ~all"` |
| **`SRV`** | Service discovery (`_service._proto.name` $\rightarrow$ priority, weight, port, target) | `_sip._tcp.example.com -> 5060` |
| **`PTR`** | Reverse DNS lookup (`in-addr.arpa` / `ip6.arpa`) mapping IP $\rightarrow$ hostname | `34.216.184.93.in-addr.arpa` |
| **`CAA`** | Certification Authority Authorization restricting which CAs may issue certs | `0 issue "letsencrypt.org"` |

### DNSSEC Chain of Trust
Standard DNS is unauthenticated and vulnerable to **cache poisoning**. **DNSSEC** adds cryptographic signatures (integrity and authenticity, *not* confidentiality):
1. Each zone holds a **ZSK (Zone Signing Key)** to sign RRsets (`RRSIG` records) and a **KSK (Key Signing Key)** to sign its `DNSKEY` RRset.
2. The parent zone stores a **DS (Delegation Signer)** record containing a cryptographic hash of the child's KSK.
3. A validating resolver walks from the hardcoded **Root Trust Anchor** `.` $\rightarrow$ `.com` `DS`/`DNSKEY` $\rightarrow$ `example.com` `DS`/`DNSKEY` $\rightarrow$ `RRSIG` on `A` record.
4. **NSEC / NSEC3**: Proves non-existence of a record (`NXDOMAIN`) cryptographically; NSEC3 hashes owner names to prevent zone-walking enumeration.

### Encrypted DNS: DoT vs. DoH vs. DoQ
- **DoT (DNS over TLS, TCP Port 853)**: Wraps standard DNS wire-format messages in a TLS tunnel. Easy for network firewalls to identify/manage because of dedicated port 853.
- **DoH (DNS over HTTPS, TCP Port 443)**: Encapsulates DNS inside HTTPS `GET`/`POST` requests (`application/dns-message`). Blends with normal web traffic, preventing ISP snooping or port-853 blocking, but complicates enterprise split-horizon DNS.
- **DoQ (DNS over QUIC, UDP Port 853)**: Eliminates TCP HoL blocking for faster encrypted resolution.

---

## 2. Content Delivery Networks (CDNs)

A CDN places globally distributed **Edge PoPs (Points of Presence)** close to end users to reduce latency, absorb traffic spikes, and offload origin servers.

- **Anycast Routing**: All Edge PoPs announce the same public IP prefix via **BGP**. Internet routers naturally forward each user's packets to the topologically nearest healthy PoP. If a PoP fails, BGP withdraws its route and traffic shifts seamlessly within seconds.
- **Cache Mechanics**:
  - **Cache Hit**: Edge PoP serves the object directly from RAM/NVMe (`X-Cache: HIT`).
  - **Cache Miss**: Edge PoP fetches from an **Origin Shield** (an intermediate caching tier that collapses multiple edge misses into a single origin request) or directly from the Origin server.
- **Cache Control & Invalidation**: Controlled by `Cache-Control: public, max-age=3600, s-maxage=86400` (where `s-maxage` overrides `max-age` for shared CDN caches), `Vary: Accept-Encoding` (caches gzip vs. brotli variants separately), and **Surrogate-Keys** for instant tag-based purging.

---

## 3. TLS 1.2 vs. TLS 1.3, ECDHE Forward Secrecy, and PKI

### TLS 1.2 vs. TLS 1.3 Handshake & Security
| Feature | TLS 1.2 | TLS 1.3 (RFC 8446) |
| :--- | :--- | :--- |
| **Handshake Latency** | **2 RTT** (TCP + 2 RTT TLS = 3 RTT total) | **1 RTT** (Client sends `key_share` in `ClientHello`) + **0-RTT** PSK resumption |
| **Forward Secrecy (PFS)** | Optional (RSA key exchange lacks PFS) | **Mandatory** (only ephemeral `ECDHE` or `DHE` allowed) |
| **Legacy Ciphers Removed** | Allows RC4, 3DES, CBC-mode, SHA-1, static RSA | **Removed all weak ciphers**; only 5 AEAD suites allowed |
| **Handshake Encryption** | Server cert & extensions sent in **plaintext** | Everything after `ServerHello` (including **server certificate**) is **encrypted** |
| **Cipher Suite Format** | `TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256` | `TLS_AES_128_GCM_SHA256`, `TLS_AES_256_GCM_SHA384`, `TLS_CHACHA20_POLY1305_SHA256` |

### TLS 1.3 1-RTT Handshake Flow
```
Client                                                Server
  |--- ClientHello (supported_versions=1.3,              |
  |                 key_share=ECDHE_pub_C) ------------->|
  |                                                      | (Derives handshake keys)
  |<-- ServerHello (key_share=ECDHE_pub_S) --------------|
  |<-- {EncryptedExtensions, Certificate,                |
  |     CertificateVerify, Finished} --------------------| (Encrypted!)
  |--- {Finished} + [Application HTTP Data] ------------>| (1 RTT complete)
```
- **ECDHE Forward Secrecy**: Client and server generate fresh, single-use Elliptic Curve Diffie-Hellman keypairs per session. Even if an attacker records all encrypted traffic today and steals the server's long-term RSA/ECDSA private key years later, they **cannot** decrypt past sessions because the ephemeral ECDHE private keys were discarded.
- **0-RTT Early Data**: On a repeat visit using a Pre-Shared Key (PSK) from a previous session ticket, the client can send idempotent HTTP `GET` data inside the very first flight—trading replay-attack protection for zero-RTT latency.

### PKI, X.509, Certificate Transparency, and OCSP Stapling
1. **X.509 Chain of Trust**: Leaf Certificate (subject SANs like `*.example.com`) $\leftarrow$ signed by Intermediate CA $\leftarrow$ signed by Root CA (pre-installed in OS/browser trust stores).
2. **Certificate Transparency (CT)**: CAs must publish every issued certificate to public, append-only Merkle-tree **CT Logs**. Browsers require **SCTs (Signed Certificate Timestamps)** (embedded in the cert, TLS extension, or OCSP) to detect rogue or mis-issued certificates.
3. **Revocation: CRL vs. OCSP vs. OCSP Stapling**:
   - **CRL (Certificate Revocation List)**: Clients download a massive list of revoked serial numbers—slow and stale.
   - **OCSP**: Client queries the CA's OCSP responder live during TLS handshake—adds latency, fails open if CA is down, and **leaks browsing history** to the CA.
   - **OCSP Stapling**: The *web server* periodically fetches a timestamped, CA-signed OCSP response and "staples" it directly into the TLS `CertificateStatus` handshake message—zero extra client RTT and full privacy.

---

## 4. Zero Trust Networking: mTLS, Kerberos, and OAuth 2.0 / OIDC

Traditional perimeter security ("castle and moat") trusts everything inside the corporate LAN/VPN. **Zero Trust** assumes the network is always hostile ("never trust, always verify" on every request, regardless of IP).

- **mTLS (Mutual TLS)**:
  - In standard TLS, only the server presents a certificate. In **mTLS**, *both* client and server present X.509 certificates and verify each other's identity.
  - Widely used for service-to-service authentication in service meshes (Istio/Envoy) and **SPIFFE/SPIRE** (which issues short-lived cryptographic workload identities like `spiffe://prod.internal/payments` rotated every few hours).
- **Kerberos (UDP/TCP Port 88)**:
  - Symmetric-key ticket protocol used in Active Directory.
  - **Flow**: Client authenticates to the **AS (Authentication Server)** $\rightarrow$ receives a **TGT (Ticket Granting Ticket)**. To access a file server, client presents TGT to the **TGS (Ticket Granting Server)** $\rightarrow$ receives a **Service Ticket** $\rightarrow$ presents Service Ticket to the target server without ever sending the user's password over the wire.
- **OAuth 2.0 / OpenID Connect (OIDC) — Authorization Code + PKCE**:
  1. Browser redirects user to Identity Provider (`/authorize` with `code_challenge`).
  2. User logs in and consents; IdP redirects back with a short-lived `authorization_code`.
  3. Backend/app exchanges `authorization_code` + `code_verifier` at `/token` over TLS to receive an **Access Token** (JWT) and **ID Token** (OIDC user identity).

---

## 5. DDoS Attacks and Mitigation Strategies

DDoS (Distributed Denial of Service) attacks exhaust bandwidth, router/firewall state tables, or application CPU.

### Major Attack Vectors
1. **Volumetric Amplification (Reflection)**:
   - Attacker spoofs the **victim's IP** as the source IP and sends small UDP requests to open reflectors (DNS `ANY`, NTP `monlist`, Memcached `stats`).
   - Reflectors send massive responses to the victim. **Amplification factors**: DNS (~28–54×), NTP (~556×), Memcached (up to **51,000×**).
2. **Protocol / State-Exhaustion (SYN Flood)**:
   - Attacker floods a server with TCP `SYN` packets using spoofed source IPs and never completes the 3-way handshake, filling the kernel's `SYN backlog` queue with `SYN_RCVD` half-open connections.
3. **Application-Layer (L7) Flood**:
   - Legitimate-looking HTTPS `GET`/`POST` requests targeting expensive database queries or search endpoints. Hardest to distinguish from flash crowds.

### Mitigation Techniques
- **SYN Cookies**: Instead of allocating memory on `SYN`, the server encodes the connection parameters (MSS, timestamp, hash of 4-tuple + secret) into the 32-bit `ISN` of the `SYN-ACK`. Memory is allocated only if the client returns a valid `ACK` (`ISN + 1`).
- **Anycast Scrubbing & BGP Flowspec**: Redirects targeted `/24` prefixes via BGP to high-capacity scrubbing centers that drop malformed/amplified UDP traffic and forward clean traffic via GRE tunnels.
- **BCP 38 (Ingress Filtering)**: ISPs drop outbound packets whose source IP does not belong to the customer's assigned prefix, preventing IP spoofing at the source.
- **Rate Limiting & Token Bucket**: Enforces per-IP/per-ASN request quotas at the edge WAF/CDN before traffic reaches origin servers.

---

## 6. Study Questions

1. **When does a DNS client switch from UDP port 53 to TCP port 53?**
   When the server sets the `TC` (Truncated) flag in a UDP response because the answer exceeds the maximum UDP payload size (512 bytes for standard DNS, or the EDNS0 negotiated size), or during zone transfers (`AXFR`).
2. **How does DNSSEC protect against cache poisoning, and what does it NOT protect?**
   DNSSEC uses `RRSIG` and `DS`/`DNSKEY` signatures chained to the root trust anchor so resolvers can verify data integrity and authenticity. It does **not** encrypt queries/responses (for privacy, use DoT/DoH/DoQ).
3. **Why is TLS 1.3 faster and more secure than TLS 1.2?**
   TLS 1.3 reduces the handshake from 2 RTT to 1 RTT (by sending an ECDHE `key_share` in `ClientHello`), encrypts the server certificate, mandates Forward Secrecy (ECDHE), and removes weak legacy ciphers like RC4, 3DES, CBC, and static RSA.
4. **What problem does OCSP Stapling solve compared to standard OCSP?**
   Standard OCSP forces the client to contact the CA during the TLS handshake, adding latency and leaking the user's browsing history to the CA. OCSP Stapling has the web server fetch and cache the signed OCSP response and attach it directly to the TLS handshake.
5. **How do SYN Cookies prevent a TCP SYN flood from exhausting server memory?**
   The server avoids allocating state in the `SYN` queue; instead it cryptographically hashes the 4-tuple and options into the `SYN-ACK` sequence number and only allocates socket memory when the client completes the handshake with a valid `ACK`.
6. **Why can a Memcached UDP reflection attack achieve >10,000× amplification, and how do ISPs stop IP spoofing?**
   A tiny 15-byte `stats` request can trigger a multi-hundred-kilobyte response directed at the spoofed victim IP. ISPs prevent spoofing using **BCP 38** (uRPF / source address validation) at network ingress.
