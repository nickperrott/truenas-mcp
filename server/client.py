"""TrueNAS client protocol and factory function."""

from __future__ import annotations

import os
from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class TrueNASClient(Protocol):
    """Protocol for TrueNAS API backends."""

    async def connect(self) -> None: ...
    async def disconnect(self) -> None: ...
    async def call(self, method: str, *params: Any) -> Any: ...


def create_client() -> TrueNASClient:
    """Create a TrueNAS client based on TRUENAS_TRANSPORT env var."""
    transport = os.environ.get("TRUENAS_TRANSPORT", "websocket")

    if transport == "websocket":
        from server.websocket_backend import WebSocketClient

        url = os.environ.get("TRUENAS_URL", "")
        api_key = os.environ.get("TRUENAS_API_KEY", "")
        if not url:
            raise ValueError("TRUENAS_URL is required for WebSocket transport")
        if not api_key:
            raise ValueError("TRUENAS_API_KEY is required for WebSocket transport")
        return WebSocketClient(url=url, api_key=api_key)

    elif transport == "ssh":
        from server.ssh_backend import SSHClient

        host = os.environ.get("TRUENAS_SSH_HOST", "")
        user = os.environ.get("TRUENAS_SSH_USER", "root")
        if not host:
            raise ValueError("TRUENAS_SSH_HOST is required for SSH transport")
        return SSHClient(host=host, user=user)

    else:
        raise ValueError(f"Unknown transport: {transport}. Use 'websocket' or 'ssh'.")
