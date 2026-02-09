# ADR-0003: Dual Transport Backends (WebSocket + SSH)

**Status**: Accepted
**Date**: 2026-02-09
**Deciders**: Nick Perrott

## Context

The MCP server needs to connect to TrueNAS. Two connection methods are available:

1. **WebSocket** — Remote connection via `ws://host/api/current`, requires API key
2. **SSH + midclt** — Remote shell executing `midclt call method [params]` on the TrueNAS box

The user has SSH access to their TrueNAS server and requested both options be available.

## Decision

Implement both backends behind a `TrueNASClient` Protocol, selectable via the `TRUENAS_TRANSPORT` environment variable.

## Design

```
TrueNASClient (Protocol)
├── WebSocketBackend  — truenas_api_client.Client, async-wrapped
└── SSHBackend        — asyncssh, runs midclt commands
```

A `create_client()` factory reads `TRUENAS_TRANSPORT` and returns the appropriate implementation.

## Rationale

- **WebSocket** is the future-proof choice for TrueNAS 24.10+
- **SSH/midclt** works on all TrueNAS Scale versions (no API key needed, no version dependency)
- SSH is useful when WebSocket isn't available (firewall rules, VPN configs, older installs)
- Both backends share the same JSON-RPC 2.0 method signatures, so all MCP tools work identically on either

## Consequences

- Two code paths to maintain and test
- SSH backend requires `asyncssh` dependency
- SSH backend requires passwordless SSH key access to TrueNAS
- `midclt` is only available on the TrueNAS host itself (not a general-purpose JSON-RPC client)
