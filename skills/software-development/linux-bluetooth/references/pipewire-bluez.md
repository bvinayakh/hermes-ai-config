---
name: pipewire-bluez
description: Troubleshoot PipeWire bluez5 SPA plugin not loading Bluetooth audio devices.
version: 1
author: hermes
license: MIT
---

# PipeWire BlueZ Audio Troubleshooting

Use when: `wpctl status` shows no Bluetooth audio sinks/sources despite a Bluetooth device being paired and connected.

## Symptoms

- `bluetoothctl connect <MAC>` succeeds at BLE level (`Connected: yes`, `ServicesResolved: yes`) but then fails with `br-connection-profile-unavailable`
- `wpctl status` shows only Dummy Output — no Bluetooth sinks
- `pw-cli ls` shows no `bluez_output` or `bluez_input` nodes

## Root Causes

### 1. bluez5 SPA plugin not loaded by PipeWire

Check: `pw-cli ls | grep -i bluez` — if no results, the plugin isn't loading.

Fix: restart the audio stack:
```bash
systemctl --user restart wireplumber pipewire pipewire-pulse
```

Verify the plugin is configured in `/usr/share/pipewire/pipewire.conf`:
```
api.bluez5.*    = bluez5/libspa-bluez5
```

### 2. PipeWire bluez5 SPA plugin files missing

Check: `ls /usr/lib/x86_64-linux-gnu/spa-0.2/bluez5/` — should contain `libspa-bluez5.so` and codec plugins (sbc, aptx, ldac, etc.).

If missing, install: `apt-get install pipewire-audio bluez` (Debian/Ubuntu) or equivalent.

### 3. WirePlumber bluez monitor not active

Check: `journalctl --user -u wireplumber -n 50 --no-pager | grep -i bluez`

The monitor script is at `/usr/share/wireplumber/scripts/monitors/bluez.lua`.

### 4. Device is BR/EDR audio but PipeWire can't negotiate the profile

Some devices (especially non-headset speakers) advertise BLE services but require BR/EDR A2DP profiles that PipeWire may not support. The `br-connection-profile-unavailable` error means BlueZ connected at BLE but couldn't establish the audio profile.

## Diagnostic Checklist

1. `bluetoothctl show | grep -E 'Powered|PowerState'` — Bluetooth must be on
2. `bluetoothctl devices Connected` — device must show as connected
3. `wpctl status` — check for Bluetooth sinks
4. `pw-cli ls | grep -i bluez` — check for bluez nodes
5. `journalctl --user -u wireplumber -n 50 --no-pager | grep -i bluez` — check for errors
6. `ls /usr/lib/x86_64-linux-gnu/spa-0.2/bluez5/` — verify plugin files exist
7. `cat /usr/share/pipewire/pipewire.conf | grep bluez` — verify config

## Known Issues

- **BlueZ runs on system bus, PipeWire on user bus.** The bluez5 SPA plugin connects via D-Bus. If the user session can't reach `org.bluez` on the system bus, devices won't be detected.
- **HDMI/DP audio may shadow analog.** PipeWire may prefer HDMI outputs over the onboard ALC269VC analog codec. Use `wpctl set-default <sink-id>` to select the desired output.
- **Some speakers don't advertise A2DP profiles.** The TaoTronics TT-SK09 and similar speakers may only advertise BLE GATT services without A2DP/HFP profiles, making them invisible to PipeWire's audio pipeline.