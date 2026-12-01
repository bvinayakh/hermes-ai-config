---
name: linux-bluetooth
description: Enable, scan, connect, and troubleshoot Bluetooth on Linux.
version: 1
author: hermes
license: MIT
---

# Linux Bluetooth Troubleshooting

Use when: enabling Bluetooth, scanning for devices, connecting to Bluetooth peripherals, or troubleshooting Bluetooth audio on Linux.

## Enable Bluetooth

1. **Check service:** `systemctl status bluetooth` — should be active/running.
2. **Check rfkill soft block:** `cat /sys/class/rfkill/rfkill0/soft` — if `1`, clear it:
   ```bash
   echo 0 | sudo tee /sys/class/rfkill/rfkill0/soft
   ```
3. **Power on:** `bluetoothctl power on`
4. **Verify:** `bluetoothctl show | grep -E 'Powered|PowerState'` — expect `Powered: yes` and `PowerState: on`

> Pitfall: `rfkill` binary may not be installed. Use the sysfs interface directly (`/sys/class/rfkill/rfkill0/soft`) instead.

## Scan and Connect

```bash
bluetoothctl --timeout 30 scan on
bluetoothctl connect <MAC>
```

If connection fails with `br-connection-profile-unavailable`, the BLE link succeeded but the audio profile (A2DP/HFP) is unavailable — see references/pipewire-bluez.md.

## Verify Connection

```bash
bluetoothctl devices Connected
bluetoothctl info <MAC> | grep -E 'Connected|Paired'
```

## Disconnect

```bash
bluetoothctl disconnect <MAC>
```

## Turn Off

```bash
bluetoothctl power off
```

## Pitfalls

- **Devices drop during scans.** Re-scan and reconnect if a device disappears mid-operation.
- **Audio devices need PipeWire bluez5 SPA plugin.** If `wpctl status` shows no Bluetooth sinks, the plugin isn't loading audio devices — check references/pipewire-bluez.md.
- **`save` is invalid in bluetoothctl interactive menu.** Use `bluetoothctl power on` directly.
- **BLE connection ≠ audio connection.** A device may show `Connected: yes` at the BLE level but still fail audio profile negotiation. Check `ServicesResolved: yes` and the specific error message.