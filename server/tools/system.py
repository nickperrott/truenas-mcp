"""System tools — alerts, disk health, system info."""

from __future__ import annotations

from typing import Any, Callable

from mcp.server.fastmcp import FastMCP

from server.client import TrueNASClient


def register_system_tools(mcp: FastMCP, get_client: Callable[[], TrueNASClient]) -> None:
    """Register system-related tools with the MCP server."""

    @mcp.tool()
    async def get_alerts() -> list[dict[str, Any]]:
        """Get active system alerts.

        Returns alert level, message, source, datetime, and dismissal status.
        """
        client = get_client()
        alerts = await client.call("alert.list")
        results = []
        for alert in alerts:
            results.append({
                "id": alert.get("id"),
                "level": alert.get("level"),
                "message": alert.get("formatted"),
                "source": alert.get("source"),
                "datetime": alert.get("datetime", {}).get("$date") if isinstance(alert.get("datetime"), dict) else alert.get("datetime"),
                "dismissed": alert.get("dismissed"),
            })
        return results

    @mcp.tool()
    async def dismiss_alert(alert_id: str) -> dict[str, str]:
        """Dismiss a system alert.

        This is a write operation. The alert will be marked as dismissed.

        Args:
            alert_id: The ID of the alert to dismiss.
        """
        client = get_client()
        await client.call("alert.dismiss", alert_id)
        return {"dismissed": alert_id}

    @mcp.tool()
    async def get_disk_health() -> list[dict[str, Any]]:
        """Get SMART disk health status for all disks.

        Returns disk name, serial, model, size, temperature, and SMART test results.
        """
        client = get_client()
        disks = await client.call("disk.query")
        results = []
        for disk in disks:
            results.append({
                "name": disk.get("name"),
                "serial": disk.get("serial"),
                "model": disk.get("model"),
                "size": disk.get("size"),
                "type": disk.get("type"),
                "pool": disk.get("pool"),
                "temperature": disk.get("temperature"),
                "smart_enabled": disk.get("togglesmart"),
            })
        return results

    @mcp.tool()
    async def get_system_info() -> dict[str, Any]:
        """Get TrueNAS system information.

        Returns hostname, version, uptime, CPU model, memory, and system serial.
        """
        client = get_client()
        info = await client.call("system.info")
        return {
            "hostname": info.get("hostname"),
            "version": info.get("version"),
            "uptime_seconds": info.get("uptime_seconds"),
            "uptime": info.get("uptime"),
            "cpu_model": info.get("model"),
            "cores": info.get("cores"),
            "physical_cores": info.get("physical_cores"),
            "memory_bytes": info.get("physmem"),
            "system_serial": info.get("system_serial"),
            "system_product": info.get("system_product"),
            "system_manufacturer": info.get("system_manufacturer"),
            "timezone": info.get("timezone"),
            "datetime": info.get("datetime", {}).get("$date") if isinstance(info.get("datetime"), dict) else info.get("datetime"),
        }
