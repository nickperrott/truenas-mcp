# ADR-0004: Three-Tier Safety Model for Tool Execution

**Status**: Accepted
**Date**: 2026-02-09
**Deciders**: Nick Perrott

## Context

TrueNAS manages critical storage infrastructure. An AI agent with unrestricted access could:
- Destroy ZFS pools (irreversible data loss)
- Delete datasets or snapshots
- Modify share permissions (security exposure)
- Dismiss important alerts (masking real problems)

MCP tools need a safety classification to prevent destructive operations while keeping read-only workflows frictionless.

## Decision

Implement a three-tier safety classification enforced via a `PreToolUse` hook (`safety_check.py`):

| Tier | Tools | Hook Action |
|------|-------|-------------|
| **Read-only** | `list_pools`, `list_datasets`, `list_snapshots`, `list_smb_shares`, `list_nfs_shares`, `get_alerts`, `get_disk_health`, `get_system_info` | Allow silently (exit 0, no output) |
| **Write** | `create_snapshot`, `dismiss_alert` | Ask user for confirmation (`permissionDecision: "ask"`) |
| **Destructive** | Any tool matching patterns: `destroy`, `delete`, `remove`, `drop` | Deny entirely (`permissionDecision: "deny"`) |

## Rationale

- **Read-only ops are safe** — listing pools or reading alerts cannot cause harm, so requiring confirmation would add unnecessary friction
- **Write ops need a human check** — creating a snapshot is benign but the user should know it happened; dismissing an alert could mask a real problem
- **Destructive ops are blocked** — pool destruction and dataset deletion are irreversible. Even with user confirmation, the risk of accidental approval is too high for an AI-initiated action
- Pattern-based blocking catches future destructive tools without updating the allow-list

## Implementation

The hook reads JSON from stdin (tool name + input), classifies the tool, and returns a JSON decision on stdout. Non-TrueNAS tools pass through untouched.

## Consequences

- Users cannot perform destructive operations through the AI agent — they must use the TrueNAS UI or CLI directly
- New read-only or write tools must be explicitly added to the classification lists
- Unknown TrueNAS tools default to "ask" (safe fallback)
