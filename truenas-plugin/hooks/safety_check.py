#!/usr/bin/env python3
"""PreToolUse safety hook for TrueNAS plugin.

Three-tier classification:
  - Read-only tools: allow silently (exit 0, no output)
  - Write tools: ask user for confirmation (permissionDecision: "ask")
  - Destructive tools: deny entirely (permissionDecision: "deny")
  - Non-TrueNAS tools: pass through (exit 0, no output)
"""

import json
import sys

READ_ONLY_TOOLS = {
    "mcp__truenas__list_pools",
    "mcp__truenas__list_datasets",
    "mcp__truenas__list_snapshots",
    "mcp__truenas__list_smb_shares",
    "mcp__truenas__list_nfs_shares",
    "mcp__truenas__get_alerts",
    "mcp__truenas__get_disk_health",
    "mcp__truenas__get_system_info",
}

WRITE_TOOLS = {
    "mcp__truenas__create_snapshot",
    "mcp__truenas__dismiss_alert",
}

BLOCKED_PATTERNS = {"destroy", "delete", "remove", "drop"}


def make_decision(decision: str, reason: str) -> str:
    return json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,
            "permissionDecisionReason": reason,
        }
    })


def main():
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            sys.exit(0)
        data = json.loads(raw)
    except (json.JSONDecodeError, Exception):
        sys.exit(0)

    tool_name = data.get("tool_name", "")

    # Non-TrueNAS tools: pass through
    if not tool_name.startswith("mcp__truenas__"):
        sys.exit(0)

    # Read-only tools: allow silently
    if tool_name in READ_ONLY_TOOLS:
        sys.exit(0)

    # Check for destructive patterns
    tool_suffix = tool_name.replace("mcp__truenas__", "")
    if any(pattern in tool_suffix for pattern in BLOCKED_PATTERNS):
        print(make_decision("deny", f"Blocked: '{tool_suffix}' is a destructive operation"))
        sys.exit(0)

    # Write tools: ask user
    if tool_name in WRITE_TOOLS:
        tool_input = data.get("tool_input", {})
        reason = f"Write operation: {tool_suffix}"
        if "dataset" in tool_input:
            reason += f" on {tool_input['dataset']}"
        print(make_decision("ask", reason))
        sys.exit(0)

    # Unknown TrueNAS tool: ask by default
    print(make_decision("ask", f"Unknown TrueNAS operation: {tool_suffix}"))
    sys.exit(0)


if __name__ == "__main__":
    main()
