# Architecture Overview

## System Diagram

```
┌─────────────────────────────────────────────────────────┐
│ Claude Desktop / Claude Code                            │
│                                                         │
│  ┌──────────────┐   ┌────────────────────────────────┐  │
│  │ .mcpb bundle │   │ Claude Code Plugin             │  │
│  │ (Desktop     │   │  ├── 7 commands (/truenas:*)   │  │
│  │  Extension)  │   │  ├── 4 agents                  │  │
│  │              │   │  ├── 1 knowledge skill         │  │
│  │              │   │  ├── safety_check.py (hook)    │  │
│  │              │   │  └── session_context.sh (hook) │  │
│  └──────┬───────┘   └──────────┬─────────────────────┘  │
│         │                      │                        │
│         └──────────┬───────────┘                        │
│                    │ stdio                               │
│         ┌──────────▼───────────┐                        │
│         │ MCP Server (FastMCP) │                        │
│         │  server/main.py      │                        │
│         └──────────┬───────────┘                        │
└────────────────────│────────────────────────────────────┘
                     │
          ┌──────────▼──────────┐
          │  TrueNASClient      │
          │  (Protocol)         │
          └──┬──────────────┬───┘
             │              │
    ┌────────▼─────┐  ┌────▼────────────┐
    │ WebSocket    │  │ SSH Backend     │
    │ Backend      │  │ (asyncssh)     │
    │ (truenas_api │  │                │
    │  _client)    │  │ midclt call    │
    └────────┬─────┘  └────┬───────────┘
             │              │
    ┌────────▼─────┐  ┌────▼───────────┐
    │ TrueNAS      │  │ TrueNAS       │
    │ WebSocket    │  │ SSH           │
    │ JSON-RPC 2.0 │  │ → midclt     │
    └──────────────┘  └───────────────┘
```

## Components

### MCP Server (`server/`)

The core server exposes 10 tools over MCP stdio transport:

| Module | Tools | Category |
|--------|-------|----------|
| `tools/storage.py` | `list_pools`, `list_datasets`, `list_snapshots`, `create_snapshot` | Storage |
| `tools/sharing.py` | `list_smb_shares`, `list_nfs_shares` | Sharing |
| `tools/system.py` | `get_alerts`, `dismiss_alert`, `get_disk_health`, `get_system_info` | System |

**Lifecycle**: FastMCP lifespan context manager handles connect/disconnect. Tools are registered as async functions that call the client.

### Client Layer (`server/client.py`)

A `TrueNASClient` Protocol defines the interface:

```python
class TrueNASClient(Protocol):
    async def connect(self) -> None: ...
    async def disconnect(self) -> None: ...
    async def call(self, method: str, *params) -> Any: ...
```

`create_client()` factory reads `TRUENAS_TRANSPORT` env var and returns the appropriate backend.

### WebSocket Backend (`server/websocket_backend.py`)

Wraps the synchronous `truenas_api_client.Client` with `asyncio.to_thread()`. Connects to `ws://host/api/current` and authenticates with an API key.

### SSH Backend (`server/ssh_backend.py`)

Uses `asyncssh` for a persistent SSH connection. Executes `midclt call <method> [json-params]` and parses JSON output. Works on all TrueNAS Scale versions.

### Claude Code Plugin (`truenas-plugin/`)

Adds guided workflows, specialized agents, and safety enforcement on top of the MCP server. See [ADR-0005](../adr/0005-claude-code-plugin-full-option.md).

### Desktop Extension (`truenas-claude-plugin.mcpb`)

A `.mcpb` bundle for one-click install in Claude Desktop. See [ADR-0006](../adr/0006-mcpb-desktop-extension-bundle.md).

## Environment Variables

| Variable | Backend | Required | Description |
|----------|---------|----------|-------------|
| `TRUENAS_TRANSPORT` | Both | Yes | `websocket` or `ssh` |
| `TRUENAS_URL` | WebSocket | Yes | `ws://host/api/current` |
| `TRUENAS_API_KEY` | WebSocket | Yes | TrueNAS API key |
| `TRUENAS_SSH_HOST` | SSH | Yes | SSH hostname |
| `TRUENAS_SSH_USER` | SSH | No | SSH username (default: `root`) |

## Data Flow

1. User invokes a command (e.g., `/truenas:nas-health`) or Claude selects an MCP tool
2. Safety hook classifies the tool call (read/write/block) — see [ADR-0004](../adr/0004-three-tier-safety-model.md)
3. MCP server receives the tool call via stdio
4. Server dispatches to the appropriate tool function
5. Tool function calls `client.call("method.name", params)` on the selected backend
6. Backend returns JSON response from TrueNAS
7. Tool formats the response and returns it to Claude
