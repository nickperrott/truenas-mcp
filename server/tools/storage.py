"""Storage tools — pools, datasets, snapshots."""

from __future__ import annotations

from typing import Any, Callable

from mcp.server.fastmcp import FastMCP

from server.client import TrueNASClient


def register_storage_tools(mcp: FastMCP, get_client: Callable[[], TrueNASClient]) -> None:
    """Register storage-related tools with the MCP server."""

    @mcp.tool()
    async def list_pools() -> list[dict[str, Any]]:
        """List ZFS storage pools with health status and capacity.

        Returns pool name, status (ONLINE/DEGRADED/FAULTED), size, allocated,
        free space, and topology summary.
        """
        client = get_client()
        pools = await client.call("pool.query")
        results = []
        for pool in pools:
            results.append({
                "name": pool.get("name"),
                "status": pool.get("status"),
                "healthy": pool.get("healthy"),
                "size": pool.get("size"),
                "allocated": pool.get("allocated"),
                "free": pool.get("free"),
                "topology": _summarize_topology(pool.get("topology", {})),
            })
        return results

    @mcp.tool()
    async def list_datasets(pool: str | None = None) -> list[dict[str, Any]]:
        """List datasets with ZFS properties.

        Args:
            pool: Optional pool name to filter datasets. If not provided, lists all datasets.

        Returns dataset name, type, used space, available space, compression,
        mountpoint, and quota.
        """
        client = get_client()
        params: list[Any] = []
        if pool:
            params.append([["pool", "=", pool]])
        datasets = await client.call("pool.dataset.query", *params)
        results = []
        for ds in datasets:
            results.append({
                "name": ds.get("name"),
                "type": ds.get("type"),
                "used": _get_prop(ds, "used"),
                "available": _get_prop(ds, "available"),
                "compression": _get_prop(ds, "compression"),
                "mountpoint": ds.get("mountpoint"),
                "quota": _get_prop(ds, "quota"),
                "recordsize": _get_prop(ds, "recordsize"),
            })
        return results

    @mcp.tool()
    async def list_snapshots(dataset: str | None = None) -> list[dict[str, Any]]:
        """List ZFS snapshots.

        Args:
            dataset: Optional dataset name to filter snapshots. If not provided, lists all snapshots.

        Returns snapshot name, dataset, creation time, and referenced size.
        """
        client = get_client()
        params: list[Any] = []
        if dataset:
            params.append([["dataset", "=", dataset]])
        snapshots = await client.call("zfs.snapshot.query", *params)
        results = []
        for snap in snapshots:
            results.append({
                "name": snap.get("name"),
                "dataset": snap.get("dataset"),
                "created": snap.get("properties", {}).get("creation", {}).get("parsed"),
                "referenced": snap.get("properties", {}).get("referenced", {}).get("rawvalue"),
            })
        return results

    @mcp.tool()
    async def create_snapshot(dataset: str, name: str) -> dict[str, Any]:
        """Create a ZFS snapshot.

        This is a write operation. The snapshot will be named {dataset}@{name}.

        Args:
            dataset: The dataset to snapshot (e.g., "tank/data").
            name: The snapshot name suffix (e.g., "backup-2024-01-15").
        """
        client = get_client()
        result = await client.call("zfs.snapshot.create", {
            "dataset": dataset,
            "name": name,
        })
        return {"created": f"{dataset}@{name}", "result": result}


def _summarize_topology(topology: dict) -> dict[str, int]:
    """Summarize pool topology into vdev counts."""
    summary = {}
    for key in ("data", "cache", "log", "spare", "special", "dedup"):
        vdevs = topology.get(key, [])
        if vdevs:
            summary[key] = len(vdevs)
    return summary


def _get_prop(ds: dict, prop: str) -> Any:
    """Extract a ZFS property value, handling both flat and nested formats."""
    # Some API versions return {prop: {parsed: value}}, others return flat
    val = ds.get(prop)
    if isinstance(val, dict):
        return val.get("parsed", val.get("rawvalue", val.get("value")))
    return val
