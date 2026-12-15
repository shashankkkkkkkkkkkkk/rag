# Computer Networks: Worked Subnetting, IPv4/IPv6 Headers, ICMP, NAT, and Routing

## 1. Worked Subnetting & VLSM Examples
### Example 1: Fixed-Length Subnetting
Split `192.168.10.0/24` into 4 equal subnets:
- Need $2^2 = 4$ subnets $\Rightarrow$ borrow 2 bits from host portion: `/24 + 2 = /26`.
- Subnet mask: `255.255.255.192`, block size = $256 - 192 = 64$.
- Subnets:
  1. `192.168.10.0/26` (Usable: `.1`–`.62`, Broadcast: `.63`)
  2. `192.168.10.64/26` (Usable: `.65`–`.126`, Broadcast: `.127`)
  3. `192.168.10.128/26` (Usable: `.129`–`.190`, Broadcast: `.191`)
  4. `192.168.10.192/26` (Usable: `.193`–`.254`, Broadcast: `.255`)

### Example 2: VLSM (Variable Length Subnet Mask)
Allocate from `10.0.0.0/24` for: Dept A (100 hosts), Dept B (50 hosts), Point-to-Point link (2 hosts).
- **Sort largest first**:
  1. Dept A (100 hosts $\le 2^7 - 2 = 126$): `/25` (`10.0.0.0/25`, `.1`–`.126`, BC `.127`)
  2. Dept B (50 hosts $\le 2^6 - 2 = 62$): `/26` (`10.0.0.128/26`, `.129`–`.190`, BC `.191`)
  3. P2P link (2 hosts $\le 2^2 - 2 = 2$): `/30` (`10.0.0.192/30`, `.193`–`.194`, BC `.195`)

---

## 2. IPv4 Packet Header & Fragmentation
Key IPv4 header fields (minimum 20 bytes):
- **Version** (4 bits), **IHL** (Header Length), **Total Length** (16 bits).
- **Identification, Flags (`DF`, `MF`), Fragment Offset**: Control IP fragmentation when a packet exceeds the path **MTU** (typically 1500 bytes for Ethernet).
- **TTL (Time To Live)**: Decremented by 1 at each router hop; packet is dropped at 0 (prevents routing loops).
- **Protocol**: Upper-layer protocol (`6` = TCP, `17` = UDP, `1` = ICMP).
- **Header Checksum**: Recomputed at every hop because TTL changes (removed in IPv6 for faster forwarding).

---

## 3. ICMP, `ping`, and `traceroute`
- **ICMP (Internet Control Message Protocol)**: Reports errors (`Destination Unreachable`, `Time Exceeded`) and diagnostics.
- **`ping`**: Sends ICMP `Echo Request` and measures RTT from `Echo Reply`.
- **`traceroute`**: Sends probes with `TTL = 1, 2, 3, ...`; each router along the path decrements TTL to 0 and replies with ICMP `Time Exceeded`, revealing every hop.

---

## 4. Routing Protocols & NAT/PAT
- **Distance Vector (RIP)**: Routers share entire routing tables with neighbors (Bellman-Ford); suffers from **count-to-infinity** (mitigated by Split Horizon and Poison Reverse).
- **Link State (OSPF)**: Routers flood Link-State Advertisements (LSAs) so every router builds a complete topology map and runs Dijkstra's algorithm.
- **PAT (Port Address Translation / NAPT)**: Maps thousands of internal `(private_IP, private_port)` pairs to `(public_IP, unique_external_port)` in a NAT translation table.

---

## 5. Study Questions
1. **Why is IPv6 header processing faster on routers than IPv4?**
   IPv6 has a fixed 40-byte header with no header checksum and no router-level fragmentation.
2. **How does `traceroute` discover intermediate routers?**
   It sends packets with incrementing TTL values starting at 1; each router that drops a packet at `TTL=0` returns an ICMP `Time Exceeded` message with its IP address.
