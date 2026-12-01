# SMB Share Enumeration

Procedures for discovering and listing files on Windows SMB shares from a Linux host.

## Discovery Phase

### 1. Check SMB port

```bash
nmap -Pn -p 445 <target>
```

If port 445 is open, the host is running SMB. Port 139 (NetBIOS) may also be open.

### 2. Enumerate shares (no auth needed for public info)

```bash
nmap -Pn -p 445 --script smb-enum-shares <target>
```

This returns share names, types, and access status. Hidden shares (ending with `$`) are also listed.

### 3. Enumerate users (with credentials)

```bash
nmap -Pn -p 445 --script smb-enum-users --script-args smbusername=USER,smbpassword=PASS <target>
```

### 4. OS discovery

```bash
nmap -Pn -p 445 --script smb-os-discovery --script-args smbusername=USER,smbpassword=PASS <target>
```

Returns Windows version, computer name, domain/workgroup, system time.

### 5. SMB dialect check

```bash
nmap -Pn -p 445 --script smb2-capabilities,smb2-security-mode <target>
```

Returns SMB version (2.x or 3.x) and security settings. SMB3 is common on Windows 10/11.

## File Listing Phase

### Preferred: impacket smbclient.py

```bash
# Prepare commands in a file
cat > smb_cmds.txt << 'EOF'
use SHARE_NAME
pwd
ls *
tree /path
EOF

# Run non-interactively
python3 <impacket_path>/smbclient.py 'DOMAIN/USER:PASS@TARGET' -inputfile smb_cmds.txt
```

### impacket smbclient mini-shell commands

| Command | Description |
|---------|-------------|
| `use SHARE` | Connect to a share |
| `pwd` | Show current remote directory |
| `ls *` | List files (use wildcard, NOT `ls /`) |
| `tree /path` | Recursive directory listing |
| `cd PATH` | Change directory |
| `info` | Server info |
| `shares` | List shares |

**Important:** The impacket mini-shell uses `ls *` (with wildcard), NOT `ls /`. Traditional `smbclient` uses `ls /` — they are different tools.

### Alternative: nmap smb-enum-shares with credentials

```bash
nmap -Pn -p 445 --script smb-enum-shares \
  --script-args smbusername=USER,smbpassword=PASS <target>
```

## Library Compatibility Notes

| Library | Status | Notes |
|---------|--------|-------|
| `impacket smbclient.py` | **Recommended** | Reliable with SMB2/SMB3. Use `-inputfile` for batch commands. |
| `pysmb` (SMBConnection) | **Unreliable** | May get `ConnectionResetError` on SMB3 servers. |
| `nmap smb-ls` | **Unreliable** | Often fails silently on SMB3 Windows 10/11 machines. |
| `smbclient` (samba-client) | **Fallback** | Best traditional tool but requires root to install (`apt-get install smbclient`). |

## Pitfalls

- **pysmb connection reset:** pysmb's SMBConnection often fails with `ConnectionResetError` on SMB3 servers (Windows 10/11). Use impacket instead.
- **nmap smb-ls silent failure:** The `smb-ls` NSE script may produce zero output on SMB3 servers even when access is granted. Do not assume the share is empty — try impacket as a verification.
- **impacket `ls /` fails:** The impacket mini-shell requires `ls *` (wildcard), not `ls /`. Using `ls /` returns `STATUS_INVALID_PARAMETER`.
- **impacket SHARE_INFO_1 fields:** Fields are NDR objects. Access via `s.fields['shi1_netname']` which is an LPWSTR object, not a string. Use `.getData()` for raw bytes.
- **nmap host down with -Pn:** nmap may report "Host seems down" with default ping scan. Always use `-Pn` for hosts that block ICMP but have open ports.
- **NMB name resolution:** Some Windows machines require the domain in the credential string: `DOMAIN/USER:PASS@TARGET`.
- **`tree /` produces massive output:** On large shares, `tree /` can output millions of lines. List top-level with `ls *` first, then recurse only into specific directories.
- **`info` requires admin/root:** The `info` command in the impacket mini-shell returns access denied for non-admin users. It shows NetrServerInfo results (OS version, domain, etc.) but needs elevated privileges.
- **`who` shows connected sessions:** The `who` command lists all SMB sessions connected to the server, with host IP, username, active time, and idle time — useful for identifying other clients.

## Reference: Common Windows Share Names

| Share | Description |
|-------|-------------|
| `C$` | Default admin share (hidden) |
| `ADMIN$` | Windows system directory (hidden) |
| `IPC$` | Inter-process communication (hidden) |
| `E$`, `F$`, `G$` | Hidden admin shares for additional drives |
| `Users` | Public user profiles |
| `Public` | Public folder |
| `Shares` | Custom shared folder |
