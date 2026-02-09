# TrueNAS Claude Plugin

A Claude Desktop Extension and Claude Code Plugin for managing your TrueNAS server — pools, datasets, snapshots, shares, and system health.

## Install

Download the latest `.mcpb` file from [Releases](https://github.com/nickperrott/truenas-claude-plugin/releases) and double-click it (or drag it into Claude Desktop).

Claude Desktop will prompt you to configure your connection:

| Setting | Description |
|---------|-------------|
| **Transport** | `websocket` (recommended) or `ssh` |
| **TrueNAS URL** | WebSocket URL, e.g. `ws://192.168.1.100/api/current` |
| **API Key** | From TrueNAS: Settings > API Keys (stored in macOS Keychain) |
| **SSH Host** | Hostname/IP for SSH transport |
| **SSH User** | SSH username (default: `root`) |

## Tools

### Read-only (safe)
- `list_pools` — ZFS pool health, capacity, topology
- `list_datasets` — Datasets with compression, quota, usage
- `list_snapshots` — Snapshots by dataset with creation time
- `list_smb_shares` — SMB/CIFS share configuration
- `list_nfs_shares` — NFS export configuration
- `get_alerts` — Active system alerts
- `get_disk_health` — SMART status for all disks
- `get_system_info` — Hostname, version, uptime, hardware

### Write (with confirmation)
- `create_snapshot` — Create a ZFS snapshot
- `dismiss_alert` — Dismiss a system alert

## Transport Backends

### WebSocket (recommended)
Connects directly to TrueNAS via the JSON-RPC 2.0 WebSocket API (`ws://<host>/api/current`). Requires an API key. This is the native, first-class API that TrueNAS is standardizing on (25.04+).

### SSH + midclt
SSHs into TrueNAS and runs `midclt call` commands against the local middleware socket. No API key needed — uses your SSH key. Works on all TrueNAS Scale versions.

## Development

```bash
# Clone
git clone https://github.com/nickperrott/truenas-claude-plugin.git
cd truenas-claude-plugin

# Install deps
uv sync

# Run locally (for testing with Claude Desktop manual config)
TRUENAS_TRANSPORT=websocket \
TRUENAS_URL=ws://your-nas/api/current \
TRUENAS_API_KEY=your-key \
uv run python server/main.py

# Build the .mcpb bundle
npx @anthropic-ai/mcpb pack .
```

## Requirements

- TrueNAS Scale 25.04+ (for WebSocket API) or any version (for SSH)
- Python 3.11+ (managed by Claude Desktop via uv)

## License

MIT
