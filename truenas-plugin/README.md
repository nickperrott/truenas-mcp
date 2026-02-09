# TrueNAS Claude Code Plugin

A Claude Code plugin for managing TrueNAS servers — pools, datasets, snapshots, shares, and system health.

## Installation

```bash
claude plugin install /path/to/truenas-plugin
# or
claude --plugin-dir /path/to/truenas-plugin
```

## Configuration

Set environment variables before launching Claude Code:

| Variable | Description | Example |
|----------|-------------|---------|
| `TRUENAS_TRANSPORT` | `websocket` or `ssh` | `websocket` |
| `TRUENAS_URL` | WebSocket URL (if using websocket) | `ws://192.168.1.100/api/current` |
| `TRUENAS_API_KEY` | API key (if using websocket) | `1-abc123...` |
| `TRUENAS_SSH_HOST` | SSH hostname (if using ssh) | `192.168.1.100` |
| `TRUENAS_SSH_USER` | SSH user (if using ssh) | `root` |

## Commands

| Command | Description |
|---------|-------------|
| `/truenas:nas-health` | Full system health check — alerts, disk health, pool status |
| `/truenas:nas-snapshot` | Create or review snapshots for a dataset |
| `/truenas:nas-capacity` | Analyze storage capacity and plan for growth |
| `/truenas:nas-share-audit` | Audit SMB and NFS share permissions |
| `/truenas:nas-scrub-review` | Review ZFS scrub history and schedule |
| `/truenas:nas-setup` | Guided initial setup or reconfiguration |
| `/truenas:nas-troubleshoot` | Diagnose and resolve common TrueNAS issues |

## Agents

| Agent | Description |
|-------|-------------|
| Pool Investigator | Investigates degraded or unhealthy pools |
| Storage Planner | Capacity planning and growth analysis |
| Share Auditor | Deep permission and access analysis |
| Log Analyzer | Syslog and dmesg correlation for diagnostics |

## Safety Model

The plugin enforces a three-tier safety model via hooks:

- **Read-only** tools (list pools, datasets, shares, alerts, disk health, system info) run without confirmation
- **Write** tools (create snapshot, dismiss alert) require user confirmation
- **Destructive** operations (anything with destroy/delete/remove) are blocked entirely

## Transport Modes

- **WebSocket**: Connects to TrueNAS JSON-RPC 2.0 API over WebSocket. Requires API key. Recommended for TrueNAS 24.10+.
- **SSH**: Runs `midclt call` commands over SSH. Works on all TrueNAS versions. Requires SSH access.

## License

MIT
