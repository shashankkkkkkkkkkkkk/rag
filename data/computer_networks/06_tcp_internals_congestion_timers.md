# Computer Networks: TCP Internals (Congestion Control, Sliding Window, Timers, States)

## 1. TCP Header & State Machine
Key TCP header flags:
- **`SYN`**: Synchronize sequence numbers (connection start).
- **`ACK`**: Acknowledgment field is valid.
- **`FIN`**: Graceful close (no more data from sender).
- **`RST`**: Abrupt reset (port closed or invalid state).
- **`PSH`**: Push buffered data immediately to application.

### Important TCP States
`LISTEN` $\to$ `SYN_SENT` / `SYN_RCVD` $\to$ `ESTABLISHED` $\to$ `FIN_WAIT_1` / `FIN_WAIT_2` / `CLOSE_WAIT` $\to$ `TIME_WAIT` $\to$ `CLOSED`.
- **Why `TIME_WAIT` (2 × MSL, typically 60–120s)?**
  1. Ensures the final `ACK` reached the peer (if lost, peer resends `FIN` and we can re-ACK).
  2. Lets stray delayed packets from the old connection expire in the network before reusing the same `(src_ip, src_port, dst_ip, dst_port)` 4-tuple.
- **SYN Flood Attack & SYN Cookies**: Attacker sends thousands of `SYN`s without `ACK`, exhausting the server's `SYN_RCVD` queue. **SYN Cookies** encode connection state into the server's initial sequence number so no server memory is allocated until the client completes the 3-way handshake.

---

## 2. TCP Sliding Window & Silly Window Syndrome
- **Cumulative ACK**: `ACK = 1001` means all bytes up to `1000` were received; expecting byte `1001` next.
- **Effective Send Window** = $\min(\text{cwnd}, \text{rwnd}) - \text{BytesInFlight}$.
- **Zero Window Probe**: If receiver advertises `rwnd = 0`, sender pauses and periodically sends 1-byte probes so it doesn't deadlock if the window-update ACK is lost.
- **Nagle's Algorithm**: Buffers small writes until either an MSS-sized segment accumulates or the previous packet is ACKed. (Disable via `TCP_NODELAY` for low-latency interactive apps like SSH, gaming, or RPCs—and beware **Nagle + Delayed ACK** 40–200ms stalls!).

---

## 3. TCP Congestion Control (AIMD, Slow Start, Tahoe vs Reno vs CUBIC)
1. **Slow Start**: `cwnd` starts small (e.g., 10 MSS) and **doubles every RTT** (exponential growth: `+1 MSS` per ACK) until reaching `ssthresh` or packet loss.
2. **Congestion Avoidance**: Above `ssthresh`, `cwnd` grows **linearly** (`+1 MSS` per RTT — Additive Increase).
3. **Loss Detection**:
   - **3 Duplicate ACKs** (Fast Retransmit / Fast Recovery in **TCP Reno**): Signals mild congestion; halves `cwnd` (`ssthresh = cwnd / 2`, `cwnd = ssthresh`) without dropping back to 1 MSS.
   - **RTO Timeout** (severe congestion): Sets `ssthresh = cwnd / 2`, resets `cwnd = 1 MSS`, and restarts Slow Start.
4. **TCP CUBIC** (Linux default) & **BBR** (Google): CUBIC uses a cubic function of time since last loss for better high-BDP scaling; **BBR** estimates bottleneck bandwidth and min-RTT instead of relying on packet loss as the primary congestion signal.

---

## 4. Study Questions
1. **Why does TCP enter `TIME_WAIT` for $2 \times \text{MSL}$ after closing?**
   To retransmit the final `ACK` if the peer's `FIN` is resent, and to ensure old delayed packets expire before the same 4-tuple is reused.
2. **How does TCP distinguish mild packet loss from severe congestion?**
   3 Duplicate ACKs trigger Fast Retransmit and halve `cwnd` (mild loss); an RTO timeout resets `cwnd` to 1 MSS and restarts Slow Start (severe congestion).
3. **Why do low-latency apps disable Nagle's algorithm (`TCP_NODELAY`)?**
   When combined with Delayed ACKs, Nagle's algorithm can stall small writes for 40–200ms waiting for an ACK before sending the next small packet.
