"""Sharing tools — SMB and NFS shares."""

from __future__ import annotations

from typing import Any, Callable

from mcp.server.fastmcp import FastMCP

from server.client import TrueNASClient


def register_sharing_tools(mcp: FastMCP, get_client: Callable[[], TrueNASClient]) -> None:
    """Register sharing-related tools with the MCP server."""

    @mcp.tool()
    async def list_smb_shares() -> list[dict[str, Any]]:
        """List SMB/CIFS file shares.

        Returns share name, path, enabled status, comment, and access settings.
        """
        client = get_client()
        shares = await client.call("sharing.smb.query")
        results = []
        for share in shares:
            results.append({
                "id": share.get("id"),
                "name": share.get("name"),
                "path": share.get("path"),
                "enabled": share.get("enabled"),
                "comment": share.get("comment"),
                "readonly": share.get("ro"),
                "browsable": share.get("browsable"),
                "recyclebin": share.get("recyclebin"),
            })
        return results

    @mcp.tool()
    async def list_nfs_shares() -> list[dict[str, Any]]:
        """List NFS exports.

        Returns export path, enabled status, networks, hosts, and access settings.
        """
        client = get_client()
        shares = await client.call("sharing.nfs.query")
        results = []
        for share in shares:
            results.append({
                "id": share.get("id"),
                "path": share.get("path"),
                "enabled": share.get("enabled"),
                "comment": share.get("comment"),
                "networks": share.get("networks", []),
                "hosts": share.get("hosts", []),
                "readonly": share.get("ro"),
                "maproot_user": share.get("maproot_user"),
                "maproot_group": share.get("maproot_group"),
            })
        return results
