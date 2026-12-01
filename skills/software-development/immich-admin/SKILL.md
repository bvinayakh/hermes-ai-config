---
name: immich-admin
description: Administer and troubleshoot Immich photo management.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [immich, photo-management, docker, gpu, encoding]
    category: software-development
---

# Immich Administration

## When to Use

- User reports login failures, slow performance, or GPU issues with Immich
- User wants to check encoding status, manage ML models, or reset passwords
- User asks about hardware acceleration, video encoding, or ML container issues

Administer and troubleshoot an Immich self-hosted photo management instance.

## Procedure

### 1. Check Service Status

```bash
docker ps --filter name=immich --format "table {{.Names}}\t{{.Status}}"
```

All four containers should be running:
- `immich_server` — main application
- `immich_machine_learning` — ML inference (face detection, object detection, OCR)
- `immich_redis` — caching
- `nginx-proxy` — reverse proxy

### 2. Check GPU Usage

```bash
nvidia-smi --query-gpu=memory.used,memory.free,utilization.gpu,temperature.gpu --format=csv
nvidia-smi --query-compute-apps=pid,used_memory --format=csv
```

The ML container holds models in GPU VRAM. GTX 1070 (8 GB) is borderline — face detection + object detection uses ~2 GB, adding OCR or CLIP pushes toward 6-7 GB.

### 3. Check Encoding Status

```bash
# Count active ffmpeg processes
ps aux | grep -E "ffmpeg|ffprobe" | grep -v grep | grep -v defunct | wc -l

# Check if hardware encoding is active
ps aux | grep ffmpeg | grep -v grep | grep nvenc

# Check server logs for encoding
docker logs immich_server --since 5m | grep -E "encoded|Transcoding|without hardware acceleration"
```

### 4. Check ML Container Health

```bash
docker logs immich_machine_learning --tail 30 | grep -iE "error|fail|cublas|loading"
```

### 5. Query Immich Database

PostgreSQL runs on the host (not in a container). Connect with:

```bash
PGPASSWORD=postgres psql -U postgres -d immich -h 127.0.0.1
```

**Critical: The `user` table uses lowercase name (reserved SQL word) and camelCase column names.**

```sql
-- List users
SELECT email, name, isAdmin, shouldChangePassword, status, createdAt FROM "user" ORDER BY createdAt;

-- Check password hash (first 20 chars)
SELECT email, substring(password,1,20) FROM "user" WHERE email LIKE '%pattern%';
```

### 6. Reset Admin Password

Passwords are bcrypt-hashed. Generate a new hash and update the database:

```bash
# Generate bcrypt hash (use a tool or Python)
python3 -c "import bcrypt; print(bcrypt.hashpw(b'NEW_PASSWORD', bcrypt.gensalt(rounds=12)).decode())"

# Update in database
PGPASSWORD=postgres psql -U postgres -d immich -h 127.0.0.1 -c "UPDATE \"user\" SET password='HASH' WHERE email='admin@example.com';"
```

### 7. Enable NVENC Hardware Encoding

1. Log in as admin → **Admin Settings → System → Hardware Acceleration**
2. Set to **NVENC**
3. Save
4. Restart the server: `docker restart immich_server`

Verify: new encoding jobs should show `-c:v h264_nvenc` and `-hwaccel cuda` in ffmpeg args.

### 8. Manage ML Model Cache

Models are cached in the volume mounted at `./model-cache` relative to the docker-compose file. The ML container downloads models from HuggingFace/modelscope at startup.

```bash
find ./model-cache/ -maxdepth 1 -type d
# Directories: clip, facial-recognition, hf-cache, jit, ocr
```

**Removing model dirs does NOT prevent re-downloads** — the ML container fetches models from the internet when not found in cache. To prevent re-downloads, block internet access for the ML container.

## Pitfalls

- **ML container loads ALL models at startup** — server-side `ENABLED_ML_MODELS` only controls which models the server calls, not which the ML container loads. The GTX 1070 (8 GB VRAM) can handle face detection + object detection but adding OCR or CLIP causes CUBLAS resource allocation failures.
- **pysmb fails on SMB3** — do not use pysmb for SMB enumeration on Windows 10/11. Use `impacket smbclient.py` instead.
- **Imperative: PostgreSQL `user` table** — the table name is lowercase `user` (SQL reserved word), requiring double quotes in queries. Column names use camelCase (e.g., `isAdmin`, `shouldChangePassword`), not snake_case.
- **`info` command requires admin** — the `info` command in impacket smbclient returns access denied for non-admin users.
- **`tree /` on large shares** — produces millions of lines. List top-level with `ls *` first, then recurse into specific directories.
- **`ls *` not `ls /`** — impacket mini-shell requires wildcard with `ls`, not a path.
- **nmap `-Pn` required** — Windows hosts often block ICMP. Always use `-Pn` to skip host discovery.
- **nmap `smb-ls` silent failure** — may produce zero output on SMB3 servers. Verify with impacket.
- **GPU memory pressure** — the display (X11) uses ~2.3 GB, ML models use ~2-4 GB. The GTX 1070 has 8 GB total. Monitor with `nvidia-smi`.
- **D-state processes** — ffprobe processes stuck in D state (disk sleep) indicate I/O bottleneck, not CPU. Check with `ps aux | awk '$8 ~ /D/'`.
- **Load average ≠ CPU saturation** — load includes processes in D state. A load of 20 on an 8-core machine with many D-state processes means I/O wait, not CPU overload.
- **iOS app upload fails without IMMICH_URL** — when behind a reverse proxy, the server must have `IMMICH_URL=http(s)://<public-domain>` set in its environment. The protocol must match how the client connects (http or https). Without it, the server generates internal URLs (e.g. `http://immich-server:2283`) for uploads, which the iOS app cannot reach. Add to docker-compose `environment:` and restart `immich_server`.
- **nginx-proxy needs WebSocket headers for Immich** — the proxy config must include `proxy_http_version 1.1`, `Upgrade $http_upgrade`, and `Connection "upgrade"` for the iOS app's WebSocket connections to work. Without these, login may work but real-time sync and uploads fail.
- **nginx default 1MB upload limit blocks iOS photos** — nginx's default `client_max_body_size` is 1MB, which rejects any photo larger than that before it reaches Immich. Add `client_max_body_size 100M;` (or higher) to the server block in the nginx proxy config and reload: `docker exec nginx-proxy nginx -s reload`.
- **Bluetooth `off-blocked` despite rfkill state 0** — the controller can show `PowerState: off-blocked` even when `rfkill state` sysfs is 0 (unblocked). This is a hardware-level block requiring root: `echo 1 | sudo tee /sys/class/rfkill/rfkill0/state` or `echo "on" | sudo tee /sys/bus/usb/devices/1-*/power/control`. Check BIOS/UEFI for a Bluetooth toggle and look for Fn key combos on the mini PC.


