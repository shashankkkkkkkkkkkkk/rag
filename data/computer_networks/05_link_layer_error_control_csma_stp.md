# Computer Networks: Physical & Data Link Layers, Framing, Error Control, and CSMA

## 1. Performance Metrics: Bandwidth, Throughput, Latency, and BDP
- **Bandwidth**: Theoretical maximum capacity of a link (bps).
- **Throughput**: Actual achieved data rate over time.
- **Total Delay (Latency)** = $\text{Transmission Delay} + \text{Propagation Delay} + \text{Queueing Delay} + \text{Processing Delay}$:
  - **Transmission Delay** ($L / R$): Time to push all $L$ bits of a packet onto the wire at rate $R$.
  - **Propagation Delay** ($d / s$): Time for a signal to travel distance $d$ at speed $s$ ($\approx 2 \times 10^8\text{ m/s}$ in fiber/copper).
- **Bandwidth-Delay Product (BDP)** = $\text{Bandwidth} \times \text{RTT}$. Represents the amount of in-flight data needed to keep the "pipe full" (critical for sizing TCP receive windows on high-speed long-distance links).

---

## 2. Framing, Error Detection, and Error Correction
### Framing Techniques
1. **Byte Stuffing (PPP/HDLC)**: Escapes flag bytes inside payload using an `ESC` byte.
2. **Bit Stuffing**: Inserts a `0` after five consecutive `1`s so the `01111110` frame delimiter never appears inside data.

### Error Detection
- **Parity Bit**: Detects all single-bit errors (even/odd parity), misses 2-bit errors.
- **Internet Checksum (16-bit one's complement sum)**: Fast in software (used in IPv4, TCP, UDP).
- **CRC (Cyclic Redundancy Check)**: Treats bits as polynomials over $\text{GF}(2)$ and divides by a generator polynomial $G(x)$ (e.g., CRC-32 in Ethernet). Detects all single-bit, double-bit, odd-bit, and burst errors up to degree of $G(x)$.
- **Hamming Distance**: Minimum bit positions differing between valid codewords. To **detect** $d$ errors requires Hamming distance $d + 1$; to **correct** $t$ errors requires $2t + 1$.

---

## 3. Reliable Data Link Protocols (ARQ)
1. **Stop-and-Wait ARQ**: Sends 1 frame, waits for ACK. Link utilization = $\frac{1}{1 + 2a}$ where $a = \frac{T_{\text{prop}}}{T_{\text{trans}}}$ (terrible on high-BDP links).
2. **Go-Back-N (GBN)**: Pipelined window of size $N \le 2^k - 1$; cumulative ACKs; receiver discards out-of-order frames, so one loss triggers retransmission of all subsequent frames.
3. **Selective Repeat (SR)**: Window size $N \le 2^{k-1}$; individual ACKs; receiver buffers out-of-order frames and only lost frames are retransmitted.

---

## 4. Medium Access Control (MAC): CSMA/CD vs CSMA/CA
- **ALOHA / Slotted ALOHA**: Random access; max efficiency $18.4\%$ (Pure) and $36.8\%$ (Slotted).
- **CSMA/CD (Collision Detection — Classic Wired Ethernet 802.3)**:
  - Listen before talking (Carrier Sense). If collision occurs while transmitting, send a jam signal and run **Binary Exponential Backoff** ($0 \dots 2^k - 1$ slots).
  - Requires $T_{\text{trans}} \ge 2 \cdot T_{\text{prop}}$ (minimum Ethernet frame size = 64 bytes) so the sender detects collisions before finishing transmission.
  - Modern switched full-duplex Ethernet eliminates collisions entirely!
- **CSMA/CA (Collision Avoidance — Wi-Fi 802.11)**:
  - Wireless radios cannot reliably detect collisions while transmitting (and suffer from the **Hidden Terminal Problem**).
  - Uses **IFS** (Interframe Space), random backoff, and optional **RTS/CTS** (Request to Send / Clear to Send) virtual carrier sensing to reserve the channel.

---

## 5. Spanning Tree Protocol (STP, IEEE 802.1D)
Switches with redundant links create **Layer 2 broadcast storms** and MAC table instability (because Ethernet frames have no TTL!).
**STP** elects a **Root Bridge** (lowest Bridge ID) and blocks redundant ports to form a loop-free spanning tree, automatically unblocking backup paths if a link fails.

---

## 6. Study Questions
1. **Why is there a minimum 64-byte frame size in classic Ethernet (CSMA/CD)?**
   So that transmission time is at least twice the maximum propagation delay ($T_{\text{trans}} \ge 2 T_{\text{prop}}$), guaranteeing the sender can detect a collision before finishing frame transmission.
2. **Why does Wi-Fi use CSMA/CA instead of CSMA/CD?**
   Wireless transceivers cannot listen for collisions while transmitting at full power, and the hidden terminal problem prevents all stations from hearing each other.
3. **Why is Spanning Tree Protocol (STP) needed in switched LANs?**
   Ethernet headers lack a TTL field, so physical loops between switches cause infinite broadcast storms; STP logically blocks redundant ports to keep a loop-free topology.
