# Computer Networks: Master Exam & Interview Reference (25 Worked Problems)

This reference compiles 25 high-yield worked problems covering CIDR/VLSM subnetting, Bandwidth-Delay Product (BDP), TCP congestion control (`cwnd`), Go-Back-N vs. Selective Repeat sequence math, fragmentation/switching, and end-to-end systems design.

---

## 1. CIDR & VLSM Subnetting Drills (Problems 1–5)

### Problem 1: Basic Subnet Mask, Network, Broadcast, and Usable Hosts
**Question:** Given IP `172.16.45.130/26`, find the subnet mask, network address, broadcast address, first/last usable host, and total usable hosts.
**Solution:**
- `/26` = 26 network bits, $32 - 26 = 6$ host bits.
- Subnet mask: `255.255.255.192` (4th octet `11000000` = $128 + 64 = 192$).
- Block size in 4th octet: $256 - 192 = 64$. Multiples of 64: `0, 64, 128, 192`.
- `130` falls in the `128–191` block:
  - **Network Address:** `172.16.45.128`
  - **Broadcast Address:** `172.16.45.191`
  - **Usable Host Range:** `172.16.45.129` – `172.16.45.190`
  - **Usable Hosts:** $2^6 - 2 = 62$.

### Problem 2: VLSM Allocation for Uneven Departments
**Question:** Allocate subnets from `192.168.10.0/24` for: Engineering (100 hosts), Sales (50 hosts), HR (25 hosts), and a Point-to-Point WAN link (2 hosts).
**Solution:** Always allocate **largest to smallest** to avoid fragmentation:
1. **Engineering (100 hosts):** Needs $2^7 - 2 = 126 \ge 100$ $\rightarrow$ `/25` (block 128): `192.168.10.0/25` (usable `.1`–`.126`, bcast `.127`).
2. **Sales (50 hosts):** Needs $2^6 - 2 = 62 \ge 50$ $\rightarrow$ `/26` (block 64): `192.168.10.128/26` (usable `.129`–`.190`, bcast `.191`).
3. **HR (25 hosts):** Needs $2^5 - 2 = 30 \ge 25$ $\rightarrow$ `/27` (block 32): `192.168.10.192/27` (usable `.193`–`.222`, bcast `.223`).
4. **WAN Link (2 hosts):** Needs $2^2 - 2 = 2$ $\rightarrow$ `/30` (block 4) or `/31` (RFC 3021): `192.168.10.224/30` (usable `.225`–`.226`, bcast `.227`). Remaining `.228`–`.255` stay free.

### Problem 3: Route Summarization (Supernetting)
**Question:** Summarize `10.20.4.0/24`, `10.20.5.0/24`, `10.20.6.0/24`, and `10.20.7.0/24` into a single CIDR route.
**Solution:** Write the 3rd octet in binary:
- `4` = `00000100`
- `5` = `00000101`
- `6` = `00000110`
- `7` = `00000111`
The first **6 bits** (`000001xx`) are identical across all four networks. Total matching prefix = $8 + 8 + 6 = 22$ bits.
**Summary Route:** `10.20.4.0/22`.

### Problem 4: Longest Prefix Match (LPM) Forwarding Table Lookup
**Question:** A router has routes: `A: 192.168.0.0/16`, `B: 192.168.128.0/18`, `C: 192.168.144.0/20`, `D: 0.0.0.0/0`. Which interface wins for destination `192.168.150.25`?
**Solution:** Check each prefix:
- `D (/0)`: Matches everything.
- `A (/16)`: `192.168` matches.
- `B (/18)`: 3rd octet range `128–191` (`10xxxxxx`). `150` is in `128–191` $\rightarrow$ matches.
- `C (/20)`: 3rd octet range `144–159` (`1001xxxx`). `150` (`10010110`) is in `144–159` $\rightarrow$ matches.
**Winner:** **`C` (`/20`)**, because Longest Prefix Match always picks the most specific (longest mask) matching route.

### Problem 5: Counting `/28` Subnets Inside a `/21` Block
**Question:** How many `/28` subnets can be carved from `10.16.0.0/21`, and how many usable hosts are in each?
**Solution:**
- Number of `/28` subnets = $2^{28 - 21} = 2^7 = 128$ subnets.
- Usable hosts per `/28` = $2^{32 - 28} - 2 = 16 - 2 = 14$ hosts.

---

## 2. Bandwidth-Delay Product (BDP), Latency & Throughput Math (Problems 6–9)

### Problem 6: Transmission Delay vs. Propagation Delay
**Question:** A 1,500-byte packet is sent over a 2,000 km fiber link (speed $2 \times 10^8\text{ m/s}$) at $100\text{ Mbps}$. Compute transmission delay ($d_{\text{trans}}$) and propagation delay ($d_{\text{prop}}$).
**Solution:**
- $d_{\text{trans}} = \frac{L}{R} = \frac{1500 \times 8\text{ bits}}{100 \times 10^6\text{ bps}} = \frac{12{,}000}{10^8} = 0.00012\text{ s} = \mathbf{0.12\text{ ms}}$.
- $d_{\text{prop}} = \frac{d}{s} = \frac{2{,}000 \times 10^3\text{ m}}{2 \times 10^8\text{ m/s}} = 0.01\text{ s} = \mathbf{10\text{ ms}}$.

### Problem 7: Bandwidth-Delay Product (BDP) and TCP Window Sizing
**Question:** A 10 Gbps WAN link has an RTT of $40\text{ ms}$. What is the BDP in bytes, and is standard 64 KB TCP receive window (`RWND`) sufficient?
**Solution:**
- $\text{BDP} = R \times \text{RTT} = (10 \times 10^9\text{ bps}) \times (0.04\text{ s}) = 4 \times 10^8\text{ bits} = \mathbf{50{,}000{,}000\text{ bytes} \approx 47.68\text{ MiB}}$.
- A 64 KB window would cap throughput at $\frac{65{,}535 \times 8}{0.04} \approx 13.1\text{ Mbps}$ (0.13% utilization!). **TCP Window Scaling (RFC 7323)** must be enabled so the window can scale up to 50 MB.

### Problem 8: Stop-and-Wait Utilization vs. Pipelined Window
**Question:** Using Problem 6's link ($d_{\text{trans}} = 0.12\text{ ms}$, $d_{\text{prop}} = 10\text{ ms}$, so $\text{RTT} = 20\text{ ms}$), what is the link utilization under Stop-and-Wait? How many packets must be in flight for 100% utilization?
**Solution:**
- Stop-and-Wait utilization: $U = \frac{d_{\text{trans}}}{d_{\text{trans}} + \text{RTT}} = \frac{0.12}{0.12 + 20} \approx \mathbf{0.596\%}$.
- For 100% utilization, window size $W \ge \frac{d_{\text{trans}} + \text{RTT}}{d_{\text{trans}}} = \frac{20.12}{0.12} \approx \mathbf{168\text{ packets}}$.

### Problem 9: Shannon Capacity with dB Conversion
**Question:** A 20 MHz Wi-Fi channel has $\text{SNR} = 30\text{ dB}$. Find its theoretical Shannon limit.
**Solution:**
- $\text{SNR}_{\text{linear}} = 10^{30/10} = 1000$.
- $C = 20 \times 10^6 \times \log_2(1001) \approx 20 \times 10^6 \times 9.967 = \mathbf{199.34\text{ Mbps}}$.

---

## 3. TCP Congestion Control (`cwnd`) Trace & Recovery Math (Problems 10–13)

### Problem 10: Tracing Slow Start, AIMD, 3-Dup-ACK, and RTO Timeout
**Question:** A TCP Reno sender has `MSS = 1 KB`, initial `cwnd = 1 MSS`, and initial `ssthresh = 8 MSS`.
- At **RTT 6**, a **Triple Duplicate ACK** occurs.
- At **RTT 10**, an **RTO Timeout** occurs.
Trace `cwnd` and `ssthresh` from RTT 1 to RTT 12.
**Solution:**
- **RTT 1:** `cwnd = 1` (Slow Start, doubles each RTT).
- **RTT 2:** `cwnd = 2`.
- **RTT 3:** `cwnd = 4`.
- **RTT 4:** `cwnd = 8` (hits `ssthresh = 8`, transitions to Congestion Avoidance / AIMD: +1 MSS per RTT).
- **RTT 5:** `cwnd = 9`.
- **RTT 6:** Reaches `10`, **3-Dup-ACK** occurs! Reno sets `ssthresh = 10 / 2 = 5`, `cwnd = 5` (Fast Recovery $\rightarrow$ Congestion Avoidance).
- **RTT 7:** `cwnd = 6`.
- **RTT 8:** `cwnd = 7`.
- **RTT 9:** `cwnd = 8`.
- **RTT 10:** Reaches `9`, **RTO Timeout** occurs! Reno sets `ssthresh = 9 / 2 = 4` (floor), **`cwnd = 1`** (resets to Slow Start).
- **RTT 11:** `cwnd = 2` (Slow Start).
- **RTT 12:** `cwnd = 4` (hits `ssthresh = 4`, enters Congestion Avoidance next RTT).

### Problem 11: TCP Steady-State Throughput Formula (Mathis Equation)
**Question:** A TCP flow has $\text{MSS} = 1460\text{ B}$, $\text{RTT} = 50\text{ ms}$, and packet loss rate $p = 0.01\%$ ($10^{-4}$). Estimate maximum TCP throughput.
**Solution:**
$$T \approx \frac{1.22 \times \text{MSS}}{\text{RTT} \times \sqrt{p}} = \frac{1.22 \times 1460 \times 8\text{ bits}}{0.05\text{ s} \times \sqrt{10^{-4}}} = \frac{14{,}249.6}{0.05 \times 0.01} = \frac{14{,}249.6}{0.0005} \approx \mathbf{28.5\text{ Mbps}}$$
Notice how even $0.01\%$ packet loss caps a high-speed link to 28.5 Mbps regardless of physical bandwidth!

### Problem 12: TCP Sequence & ACK Numbers in Action
**Question:** Client sends `SYN` with `Seq = 1000`. Server replies `SYN-ACK` with `Seq = 5000`. Client ACKs, then sends 500 bytes of HTTP `GET`, and Server replies with 1,200 bytes. Give exact `Seq` and `ACK` numbers for each step.
**Solution:**
1. Client $\rightarrow$ Server: `SYN`, `Seq=1000`.
2. Server $\rightarrow$ Client: `SYN-ACK`, `Seq=5000, ACK=1001`. (`SYN` consumes 1 seq number).
3. Client $\rightarrow$ Server: `ACK`, `Seq=1001, ACK=5001`.
4. Client $\rightarrow$ Server (500 B data): `Seq=1001, ACK=5001` (bytes `1001–1500`).
5. Server $\rightarrow$ Client (1200 B data): `Seq=5001, ACK=1501` (bytes `5001–6200`).
6. Client $\rightarrow$ Server: `ACK`, `Seq=1501, ACK=6201`.

### Problem 13: Sequence Number Wrap-Around Time
**Question:** How long does it take for TCP's 32-bit sequence number space ($2^{32} \approx 4.29 \times 10^9$ bytes) to wrap around on a 10 Gbps link?
**Solution:**
$$t_{\text{wrap}} = \frac{2^{32} \times 8\text{ bits}}{10 \times 10^9\text{ bps}} = \frac{3.436 \times 10^{10}}{10^{10}} \approx \mathbf{3.44\text{ seconds}}$$
Because 3.44 s is shorter than the 120 s MSL, **PAWS (Protection Against Wrapped Sequences)** using TCP Timestamps (RFC 7323) is mandatory on 10G+ links.

---

## 4. Reliable Data Transfer: Go-Back-N vs. Selective Repeat (Problems 14–16)

### Problem 14: Maximum Window Size for $k$-Bit Sequence Numbers
**Question:** A protocol uses $k = 4$ bits for sequence numbers (0 to 15). What is the maximum sender window size ($W$) for (a) Go-Back-N and (b) Selective Repeat?
**Solution:**
- **(a) Go-Back-N:** $W_{\max} = 2^k - 1 = 2^4 - 1 = \mathbf{15}$. (If $W = 16$, an `ACK 0` after sending `0–15` is ambiguous: did all 16 arrive or were all 16 lost?)
- **(b) Selective Repeat:** $W_{\max} = 2^{k-1} = 2^3 = \mathbf{8}$. Sender and receiver windows must not overlap across the $2^k$ space.

### Problem 15: Selective Repeat Ambiguity Proof
**Question:** Show why $W = 3$ fails in Selective Repeat when $k = 2$ (sequence numbers `0, 1, 2, 3`).
**Solution:**
1. Sender sends `0, 1, 2`. Receiver gets all three, advances window to `[3, 0, 1]`, and sends `ACK 0, 1, 2`.
2. All 3 ACKs are lost in the network.
3. Sender times out and retransmits packet `0`.
4. Receiver's window `[3, 0, 1]` includes `0`! It **mistakenly accepts the retransmitted old packet `0` as a brand-new packet `0`**, corrupting the stream. Setting $W \le 2^{k-1} = 2$ prevents this overlap.

### Problem 16: Retransmission Count on Packet Loss (GBN vs. SR)
**Question:** Sender transmits packets `1, 2, 3, 4, 5` in a pipeline ($W = 5$). Packet `2` is lost, while `3, 4, 5` arrive intact. How many total packets are transmitted (initial + retransmitted) under GBN vs. SR?
**Solution:**
- **Go-Back-N:** Receiver discards out-of-order `3, 4, 5` and keeps sending `ACK 1`. Sender times out and retransmits `2, 3, 4, 5` (4 retransmissions). Total = $5 + 4 = \mathbf{9\text{ packets}}$.
- **Selective Repeat:** Receiver buffers `3, 4, 5` and sends `ACK 3, 4, 5`. Sender only retransmits `2` (1 retransmission). Total = $5 + 1 = \mathbf{6\text{ packets}}$.

---

## 5. Fragmentation, Switching & Error Detection (Problems 17–19)

### Problem 17: IPv4 Fragmentation Calculation
**Question:** A 4,000-byte IPv4 packet (20 B header + 3,980 B payload) passes through a router with MTU = 1,200 B. List payload size, `MF`, and `Offset` for each fragment.
**Solution:** Max payload = $1200 - 20 = 1180$ B. Largest multiple of 8 $\le 1180$ is **1,176 B** ($1176 / 8 = 147$).
1. **Frag 1:** 1,176 B payload, `MF=1`, `Offset=0`.
2. **Frag 2:** 1,176 B payload, `MF=1`, `Offset=147`.
3. **Frag 3:** 1,176 B payload, `MF=1`, `Offset=294`.
4. **Frag 4:** $3980 - 3(1176) = 452$ B payload, `MF=0`, `Offset=441`.

### Problem 18: Spanning Tree Protocol (STP) Root Bridge & Port Roles
**Question:** Three switches have Bridge Priorities / MACs: `S1 (32768, aa:aa)`, `S2 (4096, bb:bb)`, `S3 (32768, cc:cc)`, connected in a triangle with equal 1 Gbps links (cost 4). Which is Root Bridge, and which port is Blocked?
**Solution:**
- Lowest Bridge ID wins: **`S2`** (priority 4096 < 32768) becomes **Root Bridge**. Both ports on `S2` are **Designated Ports**.
- `S1` and `S3` select their direct link to `S2` as their **Root Port** (cost 4).
- On the `S1–S3` segment, both have equal root path cost (4). Tie-breaker is lowest Bridge ID: `S1` (`aa:aa` < `cc:cc`) keeps its port **Designated**, and **`S3`'s port to `S1` is Blocked**.

### Problem 19: CRC Remainder Calculation
**Question:** Data `101100` is protected with generator polynomial $G(x) = x^3 + x + 1$ (`1011`). Find the 3-bit CRC FCS.
**Solution:** Append 3 zeros: `101100000`. Perform modulo-2 (XOR) division by `1011`:
- `1011 ^ 1011 = 0000`; bring down `00000` $\rightarrow$ remainder is **`000`**.
- Transmitted frame: `101100000`. (If data were `101101`, `101101000 mod2 1011`: `00001000` $\rightarrow$ `1000 ^ 1011 = 011`, so CRC = `011`).

---

## 6. End-to-End Master Walkthrough (Problems 20–21)

### Problem 20: "What happens when you type `https://google.com` in a browser?" (Cold Cache)
1. **Browser & HSTS Check:** Browser parses URL (`https`, host `google.com`, port `443`), checks **HSTS** preload list (forces HTTPS), and checks browser/OS DNS cache (miss).
2. **DHCP & Local Config (assumed done on boot):** Host already has IP, `/24` mask, Default Gateway IP, and DNS resolver IP (e.g., `8.8.8.8`).
3. **DNS Resolution (DoH/UDP 53):**
   - Host checks if `8.8.8.8` is local (no, outside `/24`), so it needs the **Default Gateway's MAC** via **ARP** (broadcast `Who has 192.168.1.1?` $\rightarrow$ unicast ARP reply).
   - Recursive resolver queries Root (`.`) $\rightarrow$ `.com` TLD $\rightarrow$ `ns1.google.com` authoritative server $\rightarrow$ returns `A`/`AAAA` IP (an **Anycast** IP routed via **BGP** to the nearest Google Edge PoP).
4. **Transport + Security (TCP + TLS 1.3 or HTTP/3 QUIC):**
   - **TCP + TLS 1.3:** 1 RTT for TCP `SYN`/`SYN-ACK`/`ACK` + 1 RTT for TLS 1.3 `ClientHello` (with `key_share`, SNI, ALPN `h2`) $\rightarrow$ `ServerHello`, encrypted `Certificate` (verified via X.509 root CA + CT SCTs + OCSP stapling), and `Finished`.
   - **HTTP/3 (QUIC):** Combines transport + TLS 1.3 into **1 RTT** over UDP 443 (0 RTT on resumption), eliminating TCP HoL blocking.
5. **HTTP Request & Response:** Browser sends `GET / HTTP/2` (compressed via HPACK). Edge server returns `200 OK` + HTML.
6. **Rendering:** Browser parses HTML into DOM, fetches CSS/JS/images over multiplexed streams, builds CSSOM + Render Tree, and paints the page.

### Problem 21: Systematic Failure Diagnosis ("Website Won't Load")
**Question:** A user reports `https://app.internal.corp` times out. How do you isolate the layer?
**Solution:** Work bottom-up or split-half:
1. **`ip addr` / `ip route`**: Verify NIC is up, has a valid IP, and has a default route.
2. **`ping <gateway>`**: Tests L2/L3 local link and ARP.
3. **`dig app.internal.corp`**: If `NXDOMAIN` or timeout, it is a **DNS** issue; if IP resolves, test `ping <IP>` / `traceroute`.
4. **`nc -zv <IP> 443`** or **`curl -v`**: If TCP `SYN` times out, check firewall/security group; if `RST`, service isn't listening on 443; if TLS fails, check expired/mismatched X.509 cert.

---

## 7. Rapid-Fire Interview Study Questions (Problems 22–25)

22. **Why does TCP use a 3-way handshake instead of a 2-way handshake?**
    Both sides must synchronize initial sequence numbers (`ISN`) and confirm bidirectional reachability; a 2-way handshake cannot verify that the server's `ISN` reached the client or distinguish delayed duplicate `SYN` packets from new connections.
23. **What is the difference between a Switch (L2) and a Router (L3) when forwarding a packet?**
    A switch forwards frames within a single broadcast domain using a MAC table (and floods unknown unicast); a router decrements TTL, strips/rewrites L2 MAC headers, and forwards packets across different IP subnets using an L3 routing table (LPM).
24. **Why does NAT break protocols like FTP or SIP, and what fixes it?**
    Protocols that embed IP addresses/ports inside the Layer 7 payload (not just L3/L4 headers) fail when NAT rewrites only the outer IP/port. Fixes include Application-Layer Gateways (ALGs), Passive FTP, or STUN/TURN/ICE.
25. **Why does HTTP/2 still suffer from Head-of-Line blocking even though it multiplexes streams?**
    All HTTP/2 streams share a single underlying TCP connection; if one TCP segment is lost, the OS kernel stalls delivery of *all* subsequent segments (affecting every stream) until that segment is retransmitted. HTTP/3 over QUIC fixes this at the transport layer.
