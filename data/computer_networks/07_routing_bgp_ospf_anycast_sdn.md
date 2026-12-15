# Computer Networks: Routing Internals (BGP, OSPF, MPLS, SDN, and Multicast)

## 1. Autonomous Systems (AS) and Intra-AS vs Inter-AS Routing
The Internet is a network of **Autonomous Systems (AS)**—networks under a single administrative domain (ISPs, cloud providers, universities), each identified by an **ASN**.
- **IGP (Interior Gateway Protocol)** — routing *inside* an AS: **OSPF**, **IS-IS**, **RIP**.
- **EGP (Exterior Gateway Protocol)** — routing *between* ASes: **BGP (Border Gateway Protocol)**.

---

## 2. OSPF (Open Shortest Path First) Deep Dive
- **Link-State**: Each router discovers its neighbors via `Hello` packets, floods **LSAs (Link-State Advertisements)** across its area, builds an identical **LSDB (Link-State Database)**, and runs **Dijkstra's SPF** algorithm.
- **Hierarchical Areas**: Large OSPF networks split into areas connected via **Area 0 (Backbone)** to limit LSA flooding and SPF computation overhead.
- **Metric**: Based on link **cost** (inversely proportional to bandwidth), supporting **ECMP (Equal-Cost Multi-Path)** load balancing.

---

## 3. BGP (Border Gateway Protocol) — The Internet's Glue
- **Path-Vector Protocol** running over **TCP port 179**.
- Prevents routing loops across ASes by carrying the full **`AS_PATH`** attribute (if a router sees its own ASN in `AS_PATH`, it rejects the route!).
- **Policy-Driven**: Unlike OSPF (which picks lowest-cost path), BGP picks routes based on business relationships (Customer > Peer > Provider) using attributes in priority order:
  1. Highest `LOCAL_PREF` (outbound preference inside the AS)
  2. Shortest `AS_PATH`
  3. Lowest `ORIGIN` / `MED` (Multi-Exit Discriminator)
  4. Hot-potato routing (closest IGP exit).
- **eBGP vs iBGP**: eBGP exchanges routes *between* different ASes; iBGP distributes external routes *inside* the same AS.

---

## 4. Cast Types: Unicast, Broadcast, Multicast, and Anycast
| Mode | Addressing | Behavior |
| :--- | :--- | :--- |
| **Unicast** | 1-to-1 | Single sender to single receiver |
| **Broadcast** | 1-to-All (subnet) | Delivered to every host in the LAN broadcast domain (not in IPv6!) |
| **Multicast** | 1-to-Many (group) | Sent once to a Class D (`224.0.0.0/4`) group; routers replicate only toward subscribed branches (IGMP / PIM) |
| **Anycast** | 1-to-Nearest | Multiple servers share one IP; BGP routes clients to the topologically closest node (used by DNS root servers & CDNs) |

---

## 5. Software-Defined Networking (SDN) & MPLS
- **Control Plane vs Data Plane**:
  - **Data Plane**: Fast per-packet forwarding in router ASICs (TCAM/FIB).
  - **Control Plane**: Computes routing tables (OSPF, BGP).
- **SDN**: Decouples the control plane into a centralized **SDN Controller** that programs switch flow tables (e.g., OpenFlow) via match-action rules.
- **MPLS (Multiprotocol Label Switching)**: Attaches short fixed-length **labels** between Layer 2 and Layer 3 headers so core routers switch packets by label lookup without inspecting full IP headers.

---

## 6. Study Questions
1. **How does BGP prevent routing loops across Autonomous Systems?**
   Each BGP route announcement carries the `AS_PATH` list of traversed AS numbers; a router drops any announcement that already contains its own ASN.
2. **Why does Anycast work for DNS and CDNs without special client support?**
   Multiple geographically distributed servers announce the exact same IP prefix via BGP, so standard Internet routing naturally directs each client to the nearest server.
3. **What is the difference between the Control Plane and Data Plane?**
   The Control Plane computes routing/forwarding tables (OSPF, BGP), while the Data Plane forwards individual packets at wire speed using those tables.
