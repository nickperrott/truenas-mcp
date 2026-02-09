# ADR-0007: Async Wrapping of Synchronous truenas_api_client

**Status**: Accepted
**Date**: 2026-02-09
**Deciders**: Nick Perrott

## Context

The MCP server uses FastMCP which is async (built on asyncio). The official `truenas_api_client` Python library is fully synchronous — all methods block the calling thread.

## Decision

Wrap all `truenas_api_client` calls with `asyncio.to_thread()` to run them in a thread pool executor without blocking the async event loop.

## Implementation

```python
async def connect(self) -> None:
    self._client = await asyncio.to_thread(Client, uri=self._url)
    success = await asyncio.to_thread(
        self._client.call, "auth.login_with_api_key", self._api_key
    )
    if not success:
        self._client.close()
        raise RuntimeError("TrueNAS authentication failed")

async def call(self, method: str, *params) -> Any:
    return await asyncio.to_thread(self._client.call, method, *params)
```

## Alternatives Considered

### Write a native async WebSocket client
- **Pro**: True async, no thread overhead
- **Con**: Would need to reimplement JSON-RPC 2.0 framing, auth, and connection management. The official library handles protocol details and edge cases.

### Use a process pool
- **Pro**: Full isolation from GIL
- **Con**: Overhead of IPC serialization for every API call. Not justified for the expected call frequency.

## Consequences

- Thread pool adds minimal overhead for the expected call volume (NAS management is low-frequency)
- The synchronous client holds a WebSocket connection in its own thread — connection lifecycle must be managed carefully
- `client.close()` (not `.disconnect()`) must be called on cleanup
