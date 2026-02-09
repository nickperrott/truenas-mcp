# ADR-0006: .mcpb Desktop Extension Bundle

**Status**: Accepted
**Date**: 2026-02-09
**Deciders**: Nick Perrott

## Context

Claude Desktop supports installing MCP servers via manual JSON config or via `.mcpb` bundles (Desktop Extensions). The `.mcpb` format provides:
- One-click install from the web
- Auto-generated settings UI from `user_config` schema
- macOS Keychain storage for sensitive fields
- UV-managed Python environment (no user dependency management)

## Decision

Package the MCP server as a `.mcpb` bundle using manifest v0.4 with UV runtime, in addition to the Claude Code plugin.

## Manifest Design

```json
{
  "manifest_version": "0.4",
  "server": {
    "type": "uv",
    "uv": { "directory": ".", "main_file": "server/main.py" },
    "mcp_config": { "command": "uv", "args": ["run", "--directory", ".", "python", "server/main.py"] }
  },
  "user_config": {
    "transport": { "title": "Transport", "description": "websocket or ssh" },
    "url": { "title": "TrueNAS URL", "description": "ws://host/api/current" },
    "api_key": { "title": "API Key", "sensitive": true }
  }
}
```

## Key Learnings

- `server.mcp_config` is required even for UV type servers (build fails without it)
- `user_config` fields do not support `enum` — use description text to document valid values
- `sensitive: true` stores the value in macOS Keychain
- Build command: `npx @anthropic-ai/mcpb pack .`

## Consequences

- Two distribution channels: `.mcpb` for Claude Desktop, plugin directory for Claude Code
- Desktop users get a simpler experience (no CLI, no env vars)
- `.mcpb` bundle is checked into the repo for easy distribution
