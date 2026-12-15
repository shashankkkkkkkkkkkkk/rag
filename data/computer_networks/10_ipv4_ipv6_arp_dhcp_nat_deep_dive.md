# Computer Networks: IPv4 vs. IPv6, Addressing, NDP, DHCP, Fragmentation, and NAT Traversal

## 1. IPv4 vs. IPv6 Header: Field-by-Field Deep Dive

IPv6 was designed to solve IPv4 address exhaustion while streamlining packet processing in hardware routers. The IPv4 header is **20 bytes** (up to 60 bytes with options) with 13 fields; the IPv6 base header is a **fixed 40 bytes** with only **8 fields**.

### Header Layouts
```
IPv4 Header (20 bytes base, variable with Options):
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|Version|  IHL  |Type of Service|          Total Length         |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|         Identification        |Flags|      Fragment Offset    |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|  Time to Live |    Protocol   |         Header Checksum       |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                       Source Address                          |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                    Destination Address                        |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+

IPv6 Base Header (Fixed 40 bytes):
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|Version| Traffic Class |           Flow Label                  |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|         Payload Length        |  Next Header  |   Hop Limit   |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                                                               |
+                         Source Address                        +
|                          (128 bits)                           |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                                                               |
+                      Destination Address                      +
|                          (128 bits)                           |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

### Field-by-Field Comparison
| IPv4 Field (Size) | IPv6 Equivalent (Size) | Key Differences & Rationale |
| :--- | :--- | :--- |
| **Version** (4 bits = `4`) | **Version** (4 bits = `6`) | Identifies IP version. |
| **IHL** (4 bits) | *Removed* | IPv6 base header is always 40 bytes, so no header length field is needed. |
| **ToS / DSCP + ECN** (8 bits) | **Traffic Class** (8 bits) | Same QoS (6-bit DSCP) and Explicit Congestion Notification (2-bit ECN) semantics. |
| *None* | **Flow Label** (20 bits) | Enables routers to identify and load-balance/QoS-treat packets of the same flow without inspecting L4 ports. |
| **Total Length** (16 bits) | **Payload Length** (16 bits) | IPv4 includes the header; IPv6 counts only bytes *after* the 40-byte base header (including extension headers). |
| **Identification, Flags, Fragment Offset** (32 bits) | *Moved to Fragment Extension Header* | **Routers never fragment IPv6 packets**. Senders must use Path MTU Discovery (PMTUD) or send $\le 1280$ bytes. |
| **Time to Live (TTL)** (8 bits) | **Hop Limit** (8 bits) | Decremented by 1 at each router; `0` triggers ICMP Time Exceeded. Renamed for accuracy. |
| **Protocol** (8 bits) | **Next Header** (8 bits) | Points either to the upper-layer protocol (`6` = TCP, `17` = UDP, `58` = ICMPv6) or the first Extension Header. |
| **Header Checksum** (16 bits) | *Removed* | Eliminated so routers do not recompute a checksum at every hop when TTL/Hop Limit decrements. L2 (CRC) and L4 (TCP/UDP checksums) handle integrity. |
| **Source / Dest IP** (32 bits each) | **Source / Dest IP** (128 bits each) | Expands address space from $2^{32}$ (~4.3 billion) to $2^{128}$ ($\approx 3.4 \times 10^{38}$). |

### IPv6 Extension Headers
Instead of IPv4's variable-length Options inside the main header, IPv6 chains optional **Extension Headers** using the `Next Header` pointer (e.g., Base Header `Next=43` $\rightarrow$ Routing Header `Next=44` $\rightarrow$ Fragment Header `Next=6` $\rightarrow$ TCP Segment). Intermediate routers skip most extension headers (except Hop-by-Hop Options, `Next=0`), enabling wire-speed ASIC forwarding.

---

## 2. IPv6 Addressing, SLAAC, and NDP vs. ARP

### Notation and Compression Rules
An IPv6 address is 128 bits written as eight 16-bit hexadecimal groups (hextets) separated by colons:
`2001:0db8:0000:0000:0000:ff00:0042:8329`
1. **Omit leading zeros** in each hextet: `2001:db8:0:0:0:ff00:42:8329`.
2. **Compress one contiguous run of all-zero hextets** with `::` (allowed **only once** per address to avoid ambiguity): `2001:db8::ff00:42:8329`.

### Address Types
| Address Type | Prefix | Scope & Purpose |
| :--- | :--- | :--- |
| **Global Unicast (GUA)** | `2000::/3` | Globally routable public IPv6 addresses (typically `/48` site, `/64` subnet). |
| **Unique Local (ULA)** | `fc00::/7` (`fd00::/8`) | Private internal addressing (analogous to RFC 1918), not routed on the public Internet. |
| **Link-Local (LLA)** | `fe80::/10` | Mandatory on every IPv6 interface; valid only on a single L2 link (never routed). Requires a zone ID when pinging (e.g., `fe80::1%eth0`). |
| **Loopback / Unspecified** | `::1/128` / `::/128` | Equivalent to `127.0.0.1` and `0.0.0.0`. |
| **Multicast** | `ff00::/8` | Replaces IPv4 broadcast (IPv6 has **no broadcast**). `ff02::1` = all nodes on link; `ff02::2` = all routers on link. |
| **Solicited-Node Multicast** | `ff02::1:ff00:0/104` | Formed by appending the last 24 bits of a unicast address (e.g., `ff02::1:ff42:8329`) so only matching NICs process neighbor queries. |

### SLAAC (Stateless Address Autoconfiguration)
1. A booting host generates a **Link-Local** address (`fe80::/64` + 64-bit Interface ID).
2. It performs **Duplicate Address Detection (DAD)** by sending a Neighbor Solicitation for its own tentative address.
3. The host sends a **Router Solicitation (RS)** to `ff02::2`; the router replies with a **Router Advertisement (RA)** containing the `/64` network prefix, MTU, and default gateway (the router's `fe80::` address).
4. The host combines the `/64` prefix with its Interface ID—either **EUI-64** (derived from its 48-bit MAC by inserting `ff:fe` in the middle and flipping the 7th U/L bit) or a **Privacy/Stable Opaque ID** (RFC 4941 / RFC 7217) to avoid tracking MAC addresses across networks.

### NDP (Neighbor Discovery Protocol) vs. ARP
IPv6 replaces IPv4's broadcast ARP with **NDP** running over **ICMPv6**:
- **ARP (IPv4)**: Broadcasts `Who has 192.168.1.1?` to `ff:ff:ff:ff:ff:ff`, waking every host on the LAN.
- **NDP (IPv6)**: Sends an ICMPv6 **Neighbor Solicitation (NS, Type 135)** to the target's **Solicited-Node Multicast** address (`ff02::1:ffxx:xxxx`). Only hosts sharing those last 24 bits process the frame. The target replies with a unicast **Neighbor Advertisement (NA, Type 136)** containing its MAC address.

---

## 3. DHCP and DHCP Relay Agents

DHCP (UDP ports `67` server, `68` client) automates IP configuration via the **DORA** exchange: **Discover** (broadcast), **Offer**, **Request** (broadcast), **Acknowledge**.

### Why DHCP Relay Agents Exist
Because `DHCP Discover` is a Layer 2/3 broadcast (`255.255.255.255`), **routers drop it by default**. Placing a dedicated DHCP server on every single VLAN/subnet is expensive and unmanageable.
- **How Relay (`ip helper-address`) Works**:
  1. The client broadcasts a `DHCP Discover` on its local subnet (e.g., `10.10.20.0/24`).
  2. The local router's interface, configured as a **DHCP Relay Agent**, intercepts the broadcast, sets the **`giaddr` (Gateway IP Address)** field in the DHCP payload to its own interface IP (`10.10.20.1`), and forwards the packet as a **unicast** to the centralized DHCP server (e.g., `10.10.1.50`).
  3. The DHCP server inspects `giaddr` (`10.10.20.1`) to select an IP from the `10.10.20.0/24` pool and unicasts the `DHCP Offer` back to `giaddr`, which relays it to the client.
  4. **Option 82 (Relay Agent Information Option)** can be inserted by switches/relays to tag the exact switch port and VLAN ID for granular IP assignment or security auditing.

In IPv6, **DHCPv6** uses UDP ports `546` (client) and `547` (server) and multicast `ff02::1:2`. Depending on the RA's `M` (Managed) and `O` (Other) flags, hosts use SLAAC alone, **Stateless DHCPv6** (SLAAC for IP + DHCPv6 for DNS servers), or **Stateful DHCPv6**.

---

## 4. IPv4 Fragmentation: Worked Byte-Offset Calculations

When an IPv4 packet exceeds an outgoing link's **MTU (Maximum Transmission Unit)** and the **DF (Don't Fragment)** bit is `0`, a router splits the payload into multiple fragments.

### Fragmentation Rules
1. Every fragment gets its own **20-byte IP header** (assuming no options) with the **same Identification** field.
2. **8-Byte Alignment**: Because the `Fragment Offset` field (13 bits) measures offsets in **8-byte (64-bit) blocks**, the payload size of every non-final fragment **must be a multiple of 8 bytes**.
3. **MF (More Fragments) Flag**: `1` for all fragments except the last; `0` for the final fragment.
4. **Fragment Offset Formula**:
   $$\text{Fragment Offset} = \frac{\text{Starting byte index of payload in original packet}}{8}$$

### Worked Example: Multi-Hop Fragmentation
A host sends a **3,000-byte** IPv4 packet (20-byte header + **2,980 bytes** of payload, `ID = 4201`, `DF = 0`).
- **Hop 1**: Outgoing link has **MTU = 1,500 bytes**.
  - Max payload per fragment = $1500 - 20 = 1480$ bytes. Is $1480$ divisible by $8$? Yes ($1480 / 8 = 185$).
  - **Frag 1**: Payload `0–1479` (1,480 B), Total Length = `1500`, `MF = 1`, `Offset = 0 / 8 = 0`.
  - **Frag 2**: Payload `1480–2959` (1,480 B), Total Length = `1500`, `MF = 1`, `Offset = 1480 / 8 = 185`.
  - **Frag 3**: Remaining payload `2960–2979` (20 B), Total Length = `40`, `MF = 0`, `Offset = 2960 / 8 = 370`.
- **Hop 2**: Frag 1 (`1500` B, payload `0–1479`) hits a link with **MTU = 600 bytes** and must be fragmented again!
  - Max payload = $600 - 20 = 580$ bytes. Largest multiple of 8 $\le 580$ is **$576$ bytes** ($576 / 8 = 72$).
  - **Frag 1a**: Payload `0–575` (576 B), Total Length = `596`, `MF = 1`, `Offset = 0`.
  - **Frag 1b**: Payload `576–1151` (576 B), Total Length = `596`, `MF = 1`, `Offset = 576 / 8 = 72`.
  - **Frag 1c**: Remaining payload of Frag 1 is `1152–1479` (328 B), Total Length = `348`, **`MF = 1`** (because Frag 1 had `MF = 1`, meaning more fragments follow in the original packet!), `Offset = 1152 / 8 = 144`.

Reassembly happens **only at the final destination host**, never at intermediate routers. If even one fragment is lost, the entire IP packet is discarded and TCP/upper layers must retransmit.

---

## 5. Carrier-Grade NAT (CGN) and NAT Traversal: STUN, TURN, ICE

### Carrier-Grade NAT (CGN / NAT444)
To stretch scarce public IPv4 addresses, ISPs place subscribers behind a second layer of NAT:
- Home router translates private LAN (`192.168.1.x`) $\rightarrow$ ISP CGN shared address (**RFC 6598** `100.64.0.0/10`) $\rightarrow$ ISP CGN gateway translates `100.64.x.y` $\rightarrow$ Public IPv4.
- **Side effects**: Breaks inbound port forwarding, complicates geolocation/abuse attribution (hundreds of users share one public IP), and limits available ephemeral ports per subscriber.

### Peer-to-Peer NAT Traversal (WebRTC, VoIP)
Two peers behind symmetric or stateful NATs cannot directly initiate inbound connections to each other's private IPs. WebRTC and VoIP solve this using **ICE** orchestrating **STUN** and **TURN**:

1. **STUN (Session Traversal Utilities for NAT)**:
   - Lightweight protocol (UDP/TCP port `3478`).
   - A client sends a binding request to a public STUN server; the server replies with the client's **Server-Reflexive Address** (the public `IP:Port` assigned by its NAT).
   - Works for direct P2P hole-punching behind **Cone NATs** (Full, Restricted, Port-Restricted), but **fails** when both peers sit behind **Symmetric NATs** (which assign a different external port per destination IP/port).
2. **TURN (Traversal Using Relays around NAT)**:
   - Fallback when direct P2P hole-punching fails (e.g., Symmetric NAT or strict corporate firewalls blocking UDP).
   - Allocates a public relay `IP:Port` on the TURN server. All media traffic flows `Peer A -> TURN Server -> Peer B`. Reliable, but incurs server bandwidth cost and added latency.
3. **ICE (Interactive Connectivity Establishment)**:
   - Coordinates both: each peer gathers three **ICE candidates**:
     1. **Host candidate** (local NIC IP:port),
     2. **Server-Reflexive candidate** (from STUN),
     3. **Relayed candidate** (from TURN).
   - Peers exchange candidates via a signaling channel (e.g., WebSocket/SIP), then run prioritized connectivity checks (Host $\rightarrow$ STUN $\rightarrow$ TURN) to select the lowest-latency working path.

---

## 6. Study Questions

1. **Why did IPv6 remove the Header Checksum field present in IPv4?**
   Because every router decrements TTL/Hop Limit, IPv4 routers had to recompute the header checksum at every hop. IPv6 relies on Layer 2 CRC and Layer 4 TCP/UDP checksums (which are mandatory in IPv6), enabling faster hardware forwarding.
2. **Compress the IPv6 address `2001:0db8:0000:0000:0a00:0000:0000:0001` following RFC 5952 rules.**
   `2001:db8::a00:0:0:1` (leading zeros removed; `::` compresses the first or longest run of zeros, and can only appear once—here both runs have length 2, so RFC 5952 picks the leftmost run).
3. **How does a DHCP server know which IP subnet pool to assign when a DHCP Relay forwards a request?**
   The relay agent populates the `giaddr` (Gateway IP Address) field with the IP of the interface where the client's broadcast arrived. The DHCP server matches `giaddr` to the corresponding subnet scope.
4. **A 2,000-byte IPv4 packet (20-byte header + 1,980-byte payload) enters a link with MTU 800 bytes. What are the payload sizes, MF flags, and Fragment Offsets?**
   Max payload = $800 - 20 = 780$ bytes; largest multiple of 8 $\le 780$ is **776 bytes**.
   - Frag 1: 776 B payload, `MF=1`, `Offset=0`.
   - Frag 2: 776 B payload, `MF=1`, `Offset=776/8 = 97`.
   - Frag 3: $1980 - 1552 = 428$ B payload, `MF=0`, `Offset=1552/8 = 194`.
5. **When does STUN fail to establish a direct peer-to-peer connection, and what steps in?**
   STUN fails when peers are behind **Symmetric NATs** (which map the same internal socket to different external ports for different destinations) or strict firewalls blocking UDP. **TURN** steps in to relay traffic through a public server.
6. **How does IPv6 NDP reduce broadcast traffic compared to IPv4 ARP?**
   Instead of broadcasting to `ff:ff:ff:ff:ff:ff`, NDP sends Neighbor Solicitations to the target's Solicited-Node Multicast address (`ff02::1:ffxx:xxxx`), so only NICs matching the last 24 bits of the target IPv6 address interrupt their CPU.
