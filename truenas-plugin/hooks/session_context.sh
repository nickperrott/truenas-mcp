#!/usr/bin/env bash
# SessionStart hook: outputs TrueNAS context for Claude's session.

echo "TrueNAS Plugin Active"
echo "====================="
echo ""
echo "Available tool categories:"
echo "  - Pool & dataset management (list_pools, list_datasets)"
echo "  - Snapshot management (list_snapshots, create_snapshot)"
echo "  - Share auditing (list_smb_shares, list_nfs_shares)"
echo "  - System health (get_alerts, get_disk_health, get_system_info)"
echo ""
echo "Safety rules:"
echo "  - Read-only tools run without confirmation"
echo "  - Write operations (create_snapshot, dismiss_alert) require user confirmation"
echo "  - Destructive operations (delete/destroy) are blocked by the safety hook"
echo ""

TRANSPORT="${TRUENAS_TRANSPORT:-not configured}"
echo "Transport: ${TRANSPORT}"

if [ "$TRANSPORT" = "websocket" ] && [ -n "$TRUENAS_URL" ]; then
    echo "URL: ${TRUENAS_URL}"
elif [ "$TRANSPORT" = "ssh" ] && [ -n "$TRUENAS_SSH_HOST" ]; then
    echo "SSH Host: ${TRUENAS_SSH_HOST}"
fi
