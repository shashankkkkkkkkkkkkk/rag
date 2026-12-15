# Computer Networks: OSI & TCP/IP Models, Data Link Layer, and IP Addressing

## 1. Network Models: OSI vs TCP/IP
### The 7-Layer OSI Model
1. **Physical Layer**: Transmits raw bitstreams over physical media (cables, fiber, radio).
2. **Data Link Layer**: Node-to-node frame delivery, MAC addressing, error detection (CRC), switching, ARP.
3. **Network Layer**: Host-to-host packet routing across networks, logical IP addressing, fragmentation.
4. **Transport Layer**: End-to-end process-to-process communication, ports, reliability, flow/congestion control (TCP, UDP).
5. **Session Layer**: Establishes, manages, and terminates sessions.
6. **Presentation Layer**: Data translation, encryption/decryption (TLS/SSL), compression.
7. **Application Layer**: User-facing network protocols (HTTP, DNS, SMTP, FTP, SSH).

### The 4-Layer TCP/IP Model
1. **Network Access (Link)** $\leftrightarrow$ OSI Layers 1–2
2. **Internet** $\leftrightarrow$ OSI Layer 3 (IP, ICMP, ARP)
3. **Transport** $\leftrightarrow$ OSI Layer 4 (TCP, UDP)
4. **Application** $\leftrightarrow$ OSI Layers 5–7

---

## 2. Data Link Layer & Switching
- **MAC Address**: 48-bit hardware address (e.g., `00:1A:2B:3C:4D:5E`) burned into a NIC.
- **ARP (Address Resolution Protocol)**: Resolves a known IPv4 address to its corresponding MAC address on a local LAN.
- **Switch vs Hub vs Router**:
  - **Hub** (Layer 1): Broadcasts incoming bits to all ports (single collision domain).
  - **Switch** (Layer 2): Learns MAC addresses per port and forwards frames selectively (each port is its own collision domain).
  - **Router** (Layer 3): Forwards IP packets between different networks (separates broadcast domains).

---

## 3. IP Addressing, Subnetting, and Routing
### IPv4 & CIDR
- **IPv4**: 32-bit address written in dotted-decimal (e.g., `192.168.1.10`).
- **CIDR (Classless Inter-Domain Routing)**: Uses prefix length `/n` (e.g., `192.168.1.0/24`), where the first `n` bits are the network prefix and `32 - n` bits are host bits.
- **Usable Hosts in `/n`**: $2^{32-n} - 2$ (excluding network address and broadcast address).
- **Private IPv4 Ranges (RFC 1918)**:
  - `10.0.0.0/8`
  - `172.16.0.0/12`
  - `192.168.0.0/16`
- **NAT (Network Address Translation)**: Maps private internal IP/port pairs to a public IP at the gateway router.

### IPv6
- **128-bit address** written in hexadecimal groups (e.g., `2001:0db8::1`), eliminating address exhaustion and simplifying header processing.

### Routing Protocols
- **OSPF (Open Shortest Path First)**: Interior link-state protocol using Dijkstra's shortest path algorithm.
- **BGP (Border Gateway Protocol)**: Exterior path-vector protocol connecting Autonomous Systems (AS) across the Internet.

---

## 4. Study Questions
1. **What is the difference between a MAC address and an IP address?**
   A MAC address is a permanent Layer 2 physical identifier used within a local network segment, while an IP address is a Layer 3 logical identifier used for routing across networks.
2. **How many usable host addresses are in a `/26` IPv4 subnet?**
   $32 - 26 = 6$ host bits, so $2^6 - 2 = 62$ usable host addresses.
