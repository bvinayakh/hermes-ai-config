---
name: remote-server-access
description: "Use when managing SSH access to servers via servers.env."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [ssh, servers, credentials, remote-access, network]
    related_skills: [local-network-audit, hermes-agent]
---

# Remote Server Access

Use when: you need to SSH into servers on the local network, run commands on them, or check if services (like a whisper STT server) are running. Manages credentials via `servers.env` and connects via the `server-ssh` helper script.

## Procedure

### 1. Set up the credential store

Create `~/.hermes/servers.env` with server definitions:

```
SERVER_<NAME>_IP=192.168.0.xxx
SERVER_<NAME>_USER=ssh_user
SERVER_<NAME>_PASSWORD=secret
SERVER_<NAME>_DESC="Short description"
```

- `<NAME>` is an uppercase identifier (e.g., `DGX`, `WEB`, `NAS`).
- `PASSWORD` is optional — if omitted, key-based auth is used instead.
- `DESC` is optional — used in the server list display.

### 2. Use the helper script

```bash
# List all configured servers
server-ssh

# Interactive SSH session
server-ssh <NAME>

# Run a single command and return
server-ssh <NAME> --command "docker ps"
```

For key-based auth, no extra packages are required. For password-based auth, the script handles the helper automatically.

### 3. Verify connectivity

Before relying on a server, confirm it is reachable:

```bash
server-ssh <NAME> --command "hostname && uptime"
```

## Pitfalls

- **Passwords in plaintext are a risk** — this pattern is for trusted local networks. For higher-security setups, use SSH keys or a secrets manager instead.

## Related

- `voice-input-setup` — whisper server setup on remote machines
- `scripts/wake-status.py` (in voice-input-setup) — real-time wake word status display
- **StrictHostKeyChecking is disabled** — the script uses `-o StrictHostKeyChecking=no` for convenience. If this is a security concern, remove that flag and accept host keys manually on first connect.
- **Server names are case-insensitive** — the script uppercases the input, so `dgx`, `DGX`, and `Dgx` all resolve to `SERVER_DGX_*`.
- **Whisper server persistence:** When checking remote whisper servers, background processes (`&`) die on shell exit. Verify the server is running in tmux (`tmux list-sessions`) or as a systemd service, not just as a backgrounded process.