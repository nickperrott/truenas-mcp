# ADR-0002: WebSocket JSON-RPC 2.0 Over REST API

**Status**: Accepted
**Date**: 2026-02-09
**Deciders**: Nick Perrott

## Context

TrueNAS provides two API surfaces:
1. **REST API v2.0** — HTTP-based, well-documented, but deprecated in 25.04 and removed in 26.04
2. **WebSocket JSON-RPC 2.0** — persistent connection to `ws://host/api/current`, the only supported API going forward

The user plans to upgrade to the latest TrueNAS version.

## Decision

Use WebSocket JSON-RPC 2.0 as the primary transport via the official `truenas_api_client` Python library.

## Rationale

- REST API has a known removal date — building on it creates guaranteed migration debt
- WebSocket supports bidirectional communication (future: event subscriptions, job progress)
- `truenas_api_client` is the official iXsystems library used internally by TrueNAS itself
- JSON-RPC 2.0 methods map 1:1 to `midclt call` commands, so both backends share the same method signatures

## Consequences

- Requires `truenas_api_client` as a dependency (git-sourced, not on PyPI)
- The client library is synchronous — must be wrapped with `asyncio.to_thread()` for the async MCP server
- URI format is `ws://host/api/current` (not `wss://`)
- Auth uses `client.call("auth.login_with_api_key", key)` which returns True/False
- Disconnect uses `client.close()` (not `.disconnect()`)
