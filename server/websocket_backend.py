"""WebSocket JSON-RPC 2.0 backend using the official truenas_api_client."""

from __future__ import annotations

import asyncio
from typing import Any

from truenas_api_client import Client


class WebSocketClient:
    """TrueNAS client using WebSocket JSON-RPC 2.0 via truenas_api_client.

    The underlying Client is synchronous, so all blocking calls are
    dispatched to a thread via asyncio.to_thread.
    """

    def __init__(self, url: str, api_key: str) -> None:
        self._url = url
        self._api_key = api_key
        self._client: Client | None = None

    async def connect(self) -> None:
        self._client = await asyncio.to_thread(Client, uri=self._url)
        success = await asyncio.to_thread(
            self._client.call, "auth.login_with_api_key", self._api_key
        )
        if not success:
            self._client.close()
            self._client = None
            raise RuntimeError("TrueNAS authentication failed — check your API key")

    async def disconnect(self) -> None:
        if self._client:
            self._client.close()
            self._client = None

    async def call(self, method: str, *params: Any) -> Any:
        if not self._client:
            raise RuntimeError("Client not connected. Call connect() first.")
        return await asyncio.to_thread(self._client.call, method, *params)
