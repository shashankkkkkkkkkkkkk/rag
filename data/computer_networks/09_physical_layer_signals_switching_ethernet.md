# Computer Networks: Physical Layer, Signals, Switching, Ethernet, and Wireless

## 1. Analog vs. Digital Signals and Transmission Impairments

At Layer 1 (Physical Layer) of the OSI model, raw bits (`0` and `1`) are converted into physical energy—electrical voltages over copper, light pulses over optical fiber, or electromagnetic radio waves over air.

### Analog vs. Digital Signals
- **Analog Signal**: A continuous waveform whose amplitude varies smoothly over time, taking an infinite number of values within a range. Described by three parameters:
  - **Amplitude ($A$)**: Peak signal strength (measured in volts or watts).
  - **Frequency ($f$)**: Number of complete cycles per second, measured in Hertz ($\text{Hz}$); period $T = 1/f$.
  - **Phase ($\phi$)**: Horizontal shift of the waveform relative to $t = 0$, measured in degrees or radians.
- **Digital Signal**: A discrete signal with a finite number of voltage or light levels (typically two levels for binary). A digital square wave can be decomposed via Fourier analysis into an infinite sum of odd-harmonic sine waves. Because physical channels have finite **bandwidth** (range of frequencies passed without severe attenuation), higher harmonics are clipped, rounding the square wave edges.
- **Baseband vs. Broadband**:
  - **Baseband**: Digital signal transmitted directly on the medium without modulating a high-frequency carrier (e.g., Ethernet over twisted-pair copper). Occupies the entire channel bandwidth starting near $0\text{ Hz}$.
  - **Broadband**: Analog modulation of a high-frequency carrier wave (ASK, FSK, PSK, QAM) so multiple channels can share the medium via Frequency-Division Multiplexing (FDM), as in Cable DOCSIS or Wi-Fi.

### Transmission Impairments
1. **Attenuation**: Loss of signal energy over distance due to resistance or absorption, measured in decibels ($\text{dB}$):
   $$\text{Loss (dB)} = 10 \log_{10}\left(\frac{P_{\text{out}}}{P_{\text{in}}}\right)$$
   If a signal loses half its power ($P_{\text{out}} = 0.5\,P_{\text{in}}$), the loss is $10 \log_{10}(0.5) \approx -3\text{ dB}$. Repeaters and amplifiers compensate for attenuation.
2. **Distortion**: Different frequency components travel at slightly different speeds in a medium (phase/delay distortion), causing the received composite waveform to smear—a phenomenon called **Inter-Symbol Interference (ISI)**.
3. **Noise**: Unwanted energy added to the signal, including thermal noise, crosstalk (coupling between adjacent copper pairs), and impulse noise. Measured by the **Signal-to-Noise Ratio (SNR)**:
   $$\text{SNR}_{\text{dB}} = 10 \log_{10}\left(\frac{P_{\text{signal}}}{P_{\text{noise}}}\right)$$

---

## 2. Channel Capacity: Nyquist and Shannon Theorems

Two foundational theorems govern the maximum theoretical data rate of a communication channel.

### Nyquist Bit Rate (Noiseless Channel)
Harry Nyquist proved that for a **noiseless** channel of bandwidth $B$ (in $\text{Hz}$) using $V$ discrete signal levels (symbols), the maximum symbol rate is $2B$ baud, and the maximum bit rate is:
$$C_{\text{Nyquist}} = 2 B \log_2(V) \quad \text{(bits/sec)}$$
- **Baud rate vs. Bit rate**: Baud rate is symbols per second; bit rate is $\text{baud} \times \log_2(V)$. If a system uses 64-QAM ($V = 64$), each symbol encodes $\log_2(64) = 6$ bits.
- **Worked Example 1**: A noiseless telephone channel has bandwidth $B = 3000\text{ Hz}$ and transmits signals with $V = 8$ voltage levels.
  $$C = 2 \times 3000 \times \log_2(8) = 6000 \times 3 = 18{,}000\text{ bps} = 18\text{ kbps}$$

### Shannon-Hartley Capacity (Noisy Channel)
Claude Shannon incorporated thermal noise to find the absolute upper bound on error-free transmission over a channel with additive white Gaussian noise (AWGN):
$$C_{\text{Shannon}} = B \log_2(1 + \text{SNR}) \quad \text{(bits/sec)}$$
Note that $\text{SNR}$ in this formula is a **linear power ratio**, NOT in decibels. Convert first using $\text{SNR} = 10^{\text{SNR}_{\text{dB}} / 10}$.

- **Worked Example 2**: A channel has bandwidth $B = 1\text{ MHz}$ and $\text{SNR}_{\text{dB}} = 20\text{ dB}$. Find the maximum capacity and the required number of signal levels $V$ to approach it.
  1. Convert $\text{SNR}_{\text{dB}}$ to linear: $\text{SNR} = 10^{20/10} = 10^2 = 100$.
  2. Shannon capacity:
     $$C = 10^6 \times \log_2(1 + 100) = 10^6 \times \log_2(101) \approx 10^6 \times 6.658 = 6.658\text{ Mbps}$$
  3. Equate to Nyquist to find required levels $V$:
     $$2 \times 10^6 \times \log_2(V) = 6.658 \times 10^6 \implies \log_2(V) = 3.329 \implies V \approx 10.05$$
     In practice, we choose $V = 8$ (3 bits/symbol, $6\text{ Mbps}$) for reliable decoding without exceeding the Shannon limit.

---

## 3. Line Coding and Block Coding: NRZ, Manchester, and 4B5B

Line coding maps binary data onto voltage or light transitions while solving two practical hardware problems: **clock recovery** (preventing long runs of identical bits from causing receiver clock drift) and **DC balance** (keeping average voltage near zero so transformers and AC-coupled links do not saturate).

| Encoding Scheme | Bit `0` Representation | Bit `1` Representation | Clock Recovery | DC Component | Bandwidth Efficiency | Used In |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **NRZ-L** (Non-Return-to-Zero Level) | High (or Low) voltage | Low (or High) voltage | Poor (long runs of `0` or `1` have no transitions) | High (unbalanced) | 100% (1 baud = 1 bit) | Internal buses, RS-232 |
| **NRZ-I** (Non-Return-to-Zero Inverted) | No transition at start of bit | Transition at start of bit | Poor on long runs of `0`s | High | 100% | USB (with bit stuffing), FDDI |
| **Manchester** (IEEE 802.3) | High-to-Low transition at mid-bit | Low-to-High transition at mid-bit | **Guaranteed** (transition every bit) | **Zero** (balanced) | **50%** (2 baud per bit) | 10BASE-T Ethernet |
| **Differential Manchester** | Transition at start AND mid-bit | No transition at start; transition at mid-bit | **Guaranteed** | **Zero** | **50%** | Token Ring (IEEE 802.5) |
| **4B5B + MLT-3** | Maps 4 data bits to 5-bit code | Max 3 consecutive `0`s in 5-bit code | Good (via 4B5B + NRZ-I/MLT-3) | Low | **80%** (4/5 = 80%) | 100BASE-TX Fast Ethernet |

### How 4B5B Works
Manchester encoding wastes 50% of channel bandwidth (10 Mbps requires 20 MHz baud rate). To run **100BASE-TX** (100 Mbps) over Cat5 copper without needing a 200 MHz signal, Ethernet uses **4B5B** block coding followed by **MLT-3** (Multi-Level Transmit-3, which cycles through $-V, 0, +V, 0$).
- Every 4-bit nibble ($2^4 = 16$ combinations) is mapped to a 5-bit symbol ($2^5 = 32$ combinations).
- The 16 chosen 5-bit symbols are selected so that **no symbol starts with more than one `0` or ends with more than two `0`s**, guaranteeing at most three consecutive `0`s across any boundary.
- The remaining 16 unused 5-bit codes serve as control symbols (e.g., `11111` = Idle, `11000` + `10001` = Start-of-Stream delimiter).
- Because 4B5B is 80% efficient, 100 Mbps of data requires $100 \times (5/4) = 125\text{ Mbaud}$—feasible on Cat5 cable. Gigabit Ethernet (1000BASE-T) advances further using **PAM-5** across all 4 twisted pairs simultaneously, while 10GBASE-R uses **64B/66B** encoding (97% efficiency).

---

## 4. Switching Paradigms: Circuit, Packet, and Virtual Circuit

| Feature | Circuit Switching | Packet Switching (Datagram) | Virtual Circuit (VC) Switching |
| :--- | :--- | :--- | :--- |
| **Setup Phase** | Required (reserves dedicated path before data) | None (connectionless) | Required (establishes VC table state) |
| **Resource Allocation** | Dedicated bandwidth (FDM slot or TDM time slot) | Shared on demand (**statistical multiplexing**) | Shared links, optional QoS reservation |
| **Addressing in Header** | None during data phase | Full source + destination IP in every packet | Short local **VCI / Label** (swapped at each hop) |
| **Routing Decision** | Once at call setup | Per-packet independent lookup | Once at VC setup; fixed path for flow |
| **Packet Ordering** | Guaranteed in-order | May arrive out-of-order | Guaranteed in-order |
| **Failure Resilience** | Call drops if a link fails | Resilient (routes around failed links) | VC breaks and must be re-established |
| **Examples** | PSTN voice, SONET/SDH | IPv4/IPv6 Internet | MPLS, ATM, Frame Relay |

### Delay Comparison (Worked Example)
Suppose a $1\text{ MB}$ ($8 \times 10^6\text{ bits}$) file is sent across 3 hops (4 nodes) at $R = 10\text{ Mbps}$, with propagation delay $d_{\text{prop}} = 2\text{ ms}$ per link.
- **Circuit Switching** (call setup RTT = $2 \times 3 \times 2\text{ ms} = 12\text{ ms}$):
  $$T_{\text{circuit}} = T_{\text{setup}} + \frac{L}{R} + 3\,d_{\text{prop}} = 12\text{ ms} + \frac{8 \times 10^6}{10^7}\text{ s} + 6\text{ ms} = 12 + 800 + 6 = 818\text{ ms}$$
- **Packet Switching** (store-and-forward with $1000$-byte packets = $1000$ packets of $8000\text{ bits}$ each, ignoring headers):
  - Time to transmit 1 packet on 1 link: $t_p = 8000 / 10^7 = 0.8\text{ ms}$.
  - First packet reaches destination after $3 \times (0.8 + 2) = 8.4\text{ ms}$.
  - Remaining 999 packets arrive pipelined, one every $0.8\text{ ms}$: $999 \times 0.8 = 799.2\text{ ms}$.
  - Total: $8.4 + 799.2 = 807.6\text{ ms}$ (no setup overhead, and pipelining hides intermediate link transmission delays).

---

## 5. Ethernet Frame Format (IEEE 802.3) and Power over Ethernet (PoE)

### IEEE 802.3 Ethernet Frame Structure
```
+----------+-----+---------+---------+------------+-----------+--------------+-----+
| Preamble | SFD | Dst MAC | Src MAC | 802.1Q Tag | EtherType |   Payload    | FCS |
|  7 bytes | 1 B | 6 bytes | 6 bytes | 4 B (opt.) |  2 bytes  | 46–1500 B    | 4 B |
+----------+-----+---------+---------+------------+-----------+--------------+-----+
|<--- Physical Layer --->|<---------------- Data Link Frame (64–1518 B) --------->|
```
1. **Preamble (7 bytes)** + **SFD (Start Frame Delimiter, 1 byte)**: Alternating `10101010` pattern ending in `10101011` (`0xAB`) to synchronize receiver clocks. Stripped by the NIC before passing the frame up.
2. **Destination & Source MAC (6 bytes each)**: 48-bit hardware addresses (first 24 bits = OUI vendor ID, last 24 bits = device ID). Broadcast MAC is `ff:ff:ff:ff:ff:ff`.
3. **802.1Q VLAN Tag (4 bytes, optional)**: Inserted on trunk links (`TPID = 0x8100`, 3-bit PCP priority, 1-bit DEI, **12-bit VLAN ID** supporting up to 4,094 usable VLANs).
4. **EtherType / Length (2 bytes)**: Values $\ge 1536$ (`0x0600`) indicate the Layer 3 protocol (`0x0800` = IPv4, `0x0806` = ARP, `0x86DD` = IPv6). Values $\le 1500$ indicate 802.3 payload length.
5. **Payload (46–1500 bytes)**: Minimum 46 bytes (42 bytes if 802.1Q tagged) ensures a **64-byte minimum frame** so CSMA/CD collision detection works across a maximum collision domain. Shorter payloads are zero-padded. **Jumbo Frames** extend the MTU to **9,000 bytes** on data-center links to reduce CPU interrupt overhead.
6. **FCS (Frame Check Sequence, 4 bytes)**: 32-bit CRC (`CRC-32`) covering Dst MAC through Payload; corrupted frames are silently dropped.
7. **Interframe Gap (IFG)**: Mandatory 12-byte (96-bit) idle silence between consecutive frames.

### Power over Ethernet (PoE)
PoE delivers DC power (44–57 V) alongside data over standard Cat5e/Cat6 twisted-pair cabling from **PSE** (Power Sourcing Equipment, e.g., a switch) to **PD** (Powered Devices, e.g., IP cameras, VoIP phones, Wi-Fi APs).
- **IEEE 802.3af (PoE)**: Up to **15.4 W** at PSE (12.95 W guaranteed at PD) over 2 pairs.
- **IEEE 802.3at (PoE+)**: Up to **30 W** at PSE (25.5 W at PD) over 2 pairs.
- **IEEE 802.3bt (PoE++ / 4PPoE)**: Type 3 delivers **60 W** (51 W at PD); Type 4 delivers **90 W** (71.3 W at PD) using all **4 pairs** simultaneously.
- **Mode A vs. Mode B**: Mode A phantom-powers data pairs (pins 1-2, 3-6); Mode B uses spare pairs (pins 4-5, 7-8) on 100BASE-TX. PSEs perform a low-voltage resistance check ($25\text{ k}\Omega$ signature) before applying full voltage so non-PoE devices are never damaged.

---

## 6. Fiber Optics: Single-Mode vs. Multi-Mode

Optical fibers guide light pulses via **Total Internal Reflection (TIR)**: a high-refractive-index glass core ($n_1$) surrounded by lower-index cladding ($n_2$).

| Property | Multi-Mode Fiber (MMF) | Single-Mode Fiber (SMF) |
| :--- | :--- | :--- |
| **Core / Cladding Diameter** | **50 µm** or **62.5 µm** / 125 µm | **8–10 µm** (typically 9 µm) / 125 µm |
| **Light Source** | Inexpensive LED or VCSEL laser | Precision Laser Diode (Fabry-Perot / DFB) |
| **Wavelengths** | 850 nm, 1300 nm | 1310 nm, 1550 nm |
| **Propagation** | Multiple light paths (modes) bounce along core | Single axial light mode |
| **Limiting Factor** | **Modal Dispersion** (pulses spread out over distance) | Chromatic dispersion (much smaller) |
| **Typical Max Reach** | 100–550 m (at 10G–100G) | **10 km to 80+ km** (backbone, subsea) |
| **Jacket Color** | Orange (OM1/OM2), Aqua (OM3/OM4), Lime (OM5) | **Yellow** (OS1/OS2) |

Transceiver form factors like **SFP** (1G), **SFP+** (10G), **SFP28** (25G), and **QSFP28** (100G) plug into switch ports to convert electrical signals to optical wavelengths (e.g., `10GBASE-SR` for short-reach MMF vs. `10GBASE-LR` for 10 km SMF).

---

## 7. Wi-Fi 6 (802.11ax) and Wi-Fi 7 (802.11be) Basics

Modern wireless LANs operate in unlicensed **2.4 GHz**, **5 GHz**, and **6 GHz** (Wi-Fi 6E / 7) bands, shifting focus from raw peak speed to high-density efficiency.

- **Wi-Fi 6 (IEEE 802.11ax)**:
  - **OFDMA (Orthogonal Frequency-Division Multiple Access)**: Subdivides a 20/40/80/160 MHz channel into smaller **Resource Units (RUs)** so an AP can serve multiple clients simultaneously in a single transmission, slashing contention latency.
  - **1024-QAM**: Packs 10 bits per symbol (vs. 8 bits in Wi-Fi 5's 256-QAM), boosting peak throughput by ~25%.
  - **UL/DL MU-MIMO**: Allows up to 8 spatial streams simultaneously in both directions.
  - **BSS Coloring**: Tags frames with a 6-bit "color" so devices ignore co-channel interference from neighboring APs above a threshold.
  - **Target Wake Time (TWT)**: Schedules exact sleep/wake intervals for IoT devices to save battery.
- **Wi-Fi 7 (IEEE 802.11be)**:
  - **320 MHz Ultra-Wide Channels** in the 6 GHz band (double Wi-Fi 6E's 160 MHz).
  - **4096-QAM (4K-QAM)**: Encodes 12 bits per symbol (+20% over 1024-QAM at close range).
  - **Multi-Link Operation (MLO)**: Allows a client to transmit and receive across multiple bands simultaneously (e.g., 5 GHz + 6 GHz aggregated or redundant), cutting latency and improving reliability.
  - **Preamble Puncturing**: Carves out a narrow 20 MHz interfered sub-channel inside a wider 160/320 MHz channel instead of dropping the entire wide channel down to 20 MHz.

---

## 8. Study Questions

1. **A noisy 4 MHz channel has an SNR of 30 dB. What is its Shannon capacity?**
   First convert SNR from dB to linear: $\text{SNR} = 10^{30/10} = 1000$. Then $C = 4 \times 10^6 \times \log_2(1 + 1000) \approx 4 \times 10^6 \times 9.967 \approx 39.87\text{ Mbps}$.
2. **Why does 100BASE-TX use 4B5B instead of Manchester encoding?**
   Manchester encoding has 50% efficiency (100 Mbps would require 200 Mbaud, exceeding Cat5's capabilities). 4B5B provides 80% efficiency (125 Mbaud) while guaranteeing enough transitions to prevent clock drift.
3. **What is the minimum Ethernet frame size and why does it exist?**
   64 bytes (from Dst MAC through FCS, including at least 46 bytes of payload). It ensures that in half-duplex CSMA/CD, a sender is still transmitting when a collision from the farthest end of the collision domain returns, allowing reliable collision detection.
4. **In an Ethernet frame, how does a switch distinguish an EtherType from an 802.3 Length field?**
   Values $\le 1500$ (`0x05DC`) represent payload length in bytes, whereas values $\ge 1536$ (`0x0600`) represent EtherType protocol identifiers (such as `0x0800` for IPv4).
5. **Why can Single-Mode Fiber reach tens of kilometers while Multi-Mode Fiber is limited to a few hundred meters?**
   MMF's wide core (50–62.5 µm) allows multiple light modes to travel different path lengths, causing modal dispersion that smears pulses over distance. SMF's narrow 9 µm core permits only a single axial mode, eliminating modal dispersion.
6. **How does Wi-Fi 7's Multi-Link Operation (MLO) improve both throughput and latency?**
   MLO lets a device bond multiple frequency bands (e.g., 5 GHz and 6 GHz) simultaneously for a single connection, aggregating bandwidth or instantaneously sending packets on whichever band is clear.
7. **What is statistical multiplexing in packet switching, and how does it differ from circuit switching?**
   Statistical multiplexing dynamically shares link bandwidth among active flows on demand rather than reserving fixed idle time/frequency slots as circuit switching does, maximizing link utilization for bursty data traffic.
8. **How does a PoE switch avoid damaging a non-PoE device plugged into a port?**
   The PSE applies a low detection voltage first to look for the standard $25\text{ k}\Omega$ PD signature resistance; if absent, it never supplies full 48–57 V DC power.
