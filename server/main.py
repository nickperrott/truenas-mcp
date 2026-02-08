"""TrueNAS MCP Server — manage your TrueNAS from Claude Desktop."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any

from mcp.server.fastmcp import FastMCP

from server.client import TrueNASClient, create_client
from server.tools.storage import register_storage_tools
from server.tools.sharing import register_sharing_tools
from server.tools.system import register_system_tools

_client: TrueNASClient | None = None


@asynccontextmanager
async def lifespan(server: FastMCP):
    """Connect to TrueNAS on startup, disconnect on shutdown."""
    global _client
    _client = create_client()
    await _client.connect()
    try:
        yield
    finally:
        await _client.disconnect()
        _client = None


def get_client() -> TrueNASClient:
    """Get the active TrueNAS client. Raises if not connected."""
    if _client is None:
        raise RuntimeError("TrueNAS client not connected")
    return _client


mcp = FastMCP(
    "TrueNAS Manager",
    description="Manage your TrueNAS server — pools, datasets, snapshots, shares, and system health",
    lifespan=lifespan,
)

# Register all tools
register_storage_tools(mcp, get_client)
register_sharing_tools(mcp, get_client)
register_system_tools(mcp, get_client)


def main():
    """Entry point for the MCP server."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
