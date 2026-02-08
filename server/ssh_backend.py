"""SSH + midclt backend for TrueNAS API access."""

from __future__ import annotations

import json
from typing import Any

import asyncssh


class SSHClient:
    """TrueNAS client using SSH + midclt CLI."""

    def __init__(self, host: str, user: str = "root") -> None:
        self._host = host
        self._user = user
        self._conn: asyncssh.SSHClientConnection | None = None

    async def connect(self) -> None:
        self._conn = await asyncssh.connect(
            self._host,
            username=self._user,
            known_hosts=None,  # Accept host key on first connect
        )

    async def disconnect(self) -> None:
        if self._conn:
            self._conn.close()
            await self._conn.wait_closed()
            self._conn = None

    async def call(self, method: str, *params: Any) -> Any:
        if not self._conn:
            raise RuntimeError("Client not connected. Call connect() first.")

        # Build midclt command
        cmd_parts = ["midclt", "call", method]
        for param in params:
            cmd_parts.append(json.dumps(param) if not isinstance(param, str) else param)

        cmd = " ".join(cmd_parts)
        result = await self._conn.run(cmd, check=True)

        if result.stdout:
            return json.loads(result.stdout)
        return None
