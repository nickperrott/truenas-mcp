# ADR-0001: Build Custom MCP Server Over Existing Options

**Status**: Accepted
**Date**: 2026-02-09
**Deciders**: Nick Perrott

## Context

Three community TrueNAS MCP servers already exist:
- **dkimot/truenas-mcp** — Python, REST API, read-only tools
- **sstehnern/truenas-mcp** — TypeScript, REST API, full CRUD
- **jmagar/truenas-mcp** — TypeScript, REST API, basic operations

All three depend on the TrueNAS REST API, which was deprecated in 25.04 and removed in 26.04. TrueNAS is migrating to JSON-RPC 2.0 over WebSocket as the sole API surface.

## Decision

Build a custom MCP server from scratch using the WebSocket JSON-RPC 2.0 API with a dual-backend architecture (WebSocket + SSH/midclt).

## Alternatives Considered

### Option A: Fork and extend an existing server
- **Pro**: Faster initial development, existing community
- **Con**: All three use the deprecated REST API. Forking would require a near-complete rewrite of the API layer. TypeScript options would need porting to Python (for truenas_api_client compatibility).

### Option B: Wrap the REST API with a deprecation-aware adapter
- **Pro**: Works immediately on current TrueNAS versions
- **Con**: Builds on a dead API. The adapter itself becomes tech debt.

## Consequences

- Full control over API surface and tool design
- Future-proof against TrueNAS API changes
- Dual backend provides flexibility: WebSocket for modern installs, SSH/midclt for legacy or restricted environments
- More upfront work but no migration debt
