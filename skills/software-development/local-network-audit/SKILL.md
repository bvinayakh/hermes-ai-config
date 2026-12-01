---
name: local-network-audit
description: Identify devices on a local network (phones, TVs, PCs).
version: 1
author: hermes
license: MIT
---

# Local Network Audit

Identify devices connected to a local network, especially Apple devices (iPhones, Apple TVs), smart TVs, and IoT hardware.

## Procedure

1. **Find the local network range:**
   ```
   ip -4 addr show | grep 'inet ' | grep -v 127.0.0.1
   ```
   Note the subnet (e.g., `192.168.0.200/24` → scan `192.168.0.0/24`).

2. **Scan with nmap (preferred):**
   ```
   nmap -sn <subnet>  # ping sweep — light, won't trigger printers
   ```
   If nmap is not installed, install it (`apt-get install nmap`) or fall back to step 4.

3. **Resolve MAC addresses** from the nmap output or `arp -a`. Extract unique OUIs (first 6 hex chars).

4. **Look up MAC OUIs via web search** to identify vendors:
   ```
   web_search("MAC OUI <first-6-chars> vendor")
   ```
   See `references/smart-tv-iot-ouis.md` for common TV, streaming, and IoT vendor prefixes.
   Key Apple OUIs: `C0:C7:DB`, `A0:D0:DC`, `68:5E:DD` (Apple, Inc.). Also search `Apple Inc MAC OUI` for the full list.

5. **Port-scan Apple devices** to distinguish iPhone from Apple TV:
   ```
   nc -zvw1 <IP> 7000  # AirPlay → Apple TV
   nc -zvw1 <IP> 8200  # Apple TV services
   nc -zvw1 <IP> 3689  # DAAP (Apple media sharing)
   nc -zvw1 <IP> 554  # RTSP
   nc -zvw1 <IP> 5353  # mDNS
   ```
   Apple TV typically responds on 7000/8200. iPhones rarely respond on these unless actively serving.

6. **Compile results** in a table: IP, hostname (if available), MAC vendor, likely device type.

## Fallback: Python Ping Sweep (no nmap)

When nmap is unavailable and ARP cache is too sparse, use a lightweight ICMP ping sweep:
```python
import subprocess, concurrent.futures
base = "192.168.0"  # from step 1
def ping(ip):
    r = subprocess.run(['ping', '-c', '1', '-W', '1', ip], capture_output=True, timeout=2)
    return ip if r.returncode == 0 else None
with concurrent.futures.ThreadPoolExecutor(max_workers=30) as ex:
    results = [f.result() for f in [ex.submit(ping, f"{base}.{i}") for i in range(1, 255)] if f.result()]
```
This sends one ICMP ping per host with a 1-second timeout — much gentler than nmap's SYN scan.

## Pitfalls

- **ARP cache is stale.** Only shows devices that have communicated recently. A device can be connected but invisible if it hasn't sent a packet to this machine. Use a ping sweep to discover sleeping devices.
- **MAC OUI ≠ device type.** A BIOSTAR OUI on a machine running macOS doesn't mean it's an Apple device — BIOSTAR makes motherboards. Use port scanning to confirm device capabilities.
- **Private/random MACs.** Modern iOS and macOS use randomized MAC addresses for Wi-Fi. These won't match known OUIs and may appear as unknown vendors.
- **Devices in sleep mode** won't respond to port scans. Note this in your results — list them as "sleeping" rather than omitting them.
- **Smart TV OUIs are OEM modules.** Seongji Industry (`40:CA:63`, `88:57:1D`) is a display panel manufacturer; devices using their MACs are typically budget smart TVs from various brands. AzureWave (`F8:3D:C6`) is a WiFi module OEM found in some TVs and laptops.
- **IoT cameras share chipsets.** Wyze Labs has 6 OUI blocks; a Wyze device may present any of them. Absence of a Wyze OUI does not rule out a Wyze device (some use third-party radio modules). Ring has 13 OUI blocks with the same caveat.

## SMB Share Enumeration (Windows Devices)

When a discovered device is identified as Windows (via SMB port 445), enumerate its shares:

1. **Scan for SMB:** `nmap -Pn -p 445 <IP>` — use `-Pn` to skip ICMP that Windows may block.
2. **List shares:** `nmap -Pn -p 445 --script smb-enum-shares <IP>` — returns share names and access status.
3. **With credentials:** add `--script-args smbusername=USER,smbpassword=PASS` to any smb-* script.
4. **OS discovery:** `nmap -Pn -p 445 --script smb-os-discovery --script-args smbusername=USER,smbpassword=PASS <IP>`.
5. **List files:** use `impacket smbclient.py` (preferred) — see `references/smb-share-enumeration.md` for the full procedure.

> **Do NOT use pysmb** — it fails with `ConnectionResetError` on SMB3 servers (Windows 10/11). See `references/smb-share-enumeration.md` for library compatibility notes.

## References

- `references/smart-tv-iot-ouis.md` — Common smart TV, streaming device, and IoT camera OUI prefixes.
- `references/smb-share-enumeration.md` — SMB share discovery and file listing on Windows devices.