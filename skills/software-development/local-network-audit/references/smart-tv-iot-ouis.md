# Smart TV and IoT Vendor OUIs

Common MAC OUI prefixes for smart TVs, streaming devices, and IoT hardware encountered on home networks.

## Smart TVs

| OUI | Vendor | Notes |
|---|---|---|
| `40:CA:63` | Seongji Industry Co. (KR) | Display panel manufacturer; common on budget smart TVs |
| `88:57:1D` | Seongji Industry Co. (KR) | Same vendor, second block |
| `00:15:C6` | Cisco Systems (Apple TV legacy) | Older Apple TV models |
| `00:0B:C4` | Various (TCL, Hisense, etc.) | Check full MAC for exact brand |
| `D4:6A:0E` | Samsung Electronics | Samsung smart TVs |
| `50:B2:1C` | LG Electronics | LG smart TVs |
| `B8:3C:17` | Xiaomi | Mi TV, Mi Box |
| `28:6D:97` | Roku, Inc. | Roku streaming devices |
| `00:17:98` | Roku, Inc. | Roku streaming devices |
| `00:09:5B` | Philips Electronics | Philips smart TVs |
| `A0:BE:1B` | Vizio, Inc. | Vizio smart TVs |
| `F8:3D:C6` | AzureWave Technology | WiFi module OEM (found in some TVs/laptops) |

## Streaming Devices

| OUI | Vendor | Notes |
|---|---|---|
| `2C:9E:00` | Sony Interactive Entertainment | PS4, PS5 |
| `00:17:98` | Roku, Inc. | Roku stick/box |
| `28:6D:97` | Roku, Inc. | Roku stick/box |
| `38:0D:5A` | Google, Inc. | Chromecast |
| `74:C6:3B` | Google, Inc. | Chromecast, Google Nest Hub |
| `CC:A7:C1` | Google, Inc. | Google Home, Nest devices |
| `A0:BE:XX` | Amazon.com Services | Echo, Fire TV |
| `50:04:XX` | Amazon.com Services | Fire TV, Echo |

## Smart Home / IoT Cameras

| OUI | Vendor | Notes |
|---|---|---|
| `2C:AA:8E` | Wyze Labs | WyzeCam, doorbells, sensors |
| `D0:3F:27` | Wyze Labs | WyzeCam, doorbells, sensors |
| `80:48:2C` | Wyze Labs | WyzeCam, doorbells, sensors |
| `7C:78:B2` | Wyze Labs | WyzeCam, doorbells, sensors |
| `9C:76:13` | Ring LLC | Ring doorbell, security cameras |
| `54:E0:19` | Ring LLC | Ring doorbell, security cameras |
| `3C:A3:08` | Texas Instruments | IoT sensor modules (common in smart home) |
| `3C:84:27` | Espressif Inc. | ESP32-based IoT devices |
| `5E:0A:83` | Salto Systems | Smart locks, access control |

## Pitfalls

- Seongji Industry (`40:CA:63`, `88:57:1D`) is a display panel manufacturer — devices using their MACs are typically budget smart TVs, not a single brand.
- Wyze Labs has 6 OUI blocks; a Wyze device may present any of them. Absence of a Wyze OUI does not rule out a Wyze device (some use third-party radio modules).
- Ring has 13 OUI blocks; some SKUs use third-party Wi-Fi/BLE modules and may not show a Ring prefix.
- Apple TV OUIs are older (`00:15:C6`) — newer Apple TVs may use randomized MACs or newer Apple blocks.
