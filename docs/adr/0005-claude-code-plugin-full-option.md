# ADR-0005: Claude Code Plugin — Full Architecture (Option 3)

**Status**: Accepted
**Date**: 2026-02-09
**Deciders**: Nick Perrott

## Context

The MCP server provides raw tools. Three packaging options were considered for Claude Code:

1. **Minimal** — Just the MCP server (`.mcp.json` only)
2. **Standard** — MCP server + 3 commands + safety hook
3. **Full** — MCP server + 7 commands + 4 agents + 2 hooks + knowledge skill

## Decision

Option 3: Full plugin with 7 commands, 4 agents, 2 hooks, and a knowledge skill.

## Components

### Commands (7)
| Command | Purpose |
|---------|---------|
| `/truenas:nas-health` | Full system health check |
| `/truenas:nas-snapshot` | Create or review snapshots |
| `/truenas:nas-capacity` | Storage capacity analysis |
| `/truenas:nas-share-audit` | SMB/NFS permission audit |
| `/truenas:nas-scrub-review` | ZFS scrub history review |
| `/truenas:nas-setup` | Guided initial setup |
| `/truenas:nas-troubleshoot` | Diagnose common issues |

### Agents (4)
| Agent | Purpose |
|-------|---------|
| Pool Investigator | Investigate degraded or unhealthy pools |
| Storage Planner | Capacity planning and growth forecasting |
| Share Auditor | Deep permission and access analysis |
| Log Analyzer | Syslog and dmesg correlation |

### Hooks (2)
| Hook | Event | Purpose |
|------|-------|---------|
| `safety_check.py` | `PreToolUse` | Three-tier tool classification (ADR-0004) |
| `session_context.sh` | `SessionStart` | Inject TrueNAS context into every session |

### Skills (1)
| Skill | Purpose |
|-------|---------|
| `truenas-knowledge` | ZFS best practices, TrueNAS conventions, troubleshooting reference |

## Rationale

- Commands provide guided workflows for common maintenance tasks
- Agents handle multi-step investigations that benefit from specialized system prompts
- The knowledge skill ensures Claude always has ZFS context without the user needing to explain basics
- The safety hook enforces guardrails regardless of which command or agent is active
- This is a homelab tool — the extra surface area helps a single operator cover more ground

## Consequences

- 12 markdown files to maintain (content may need updates as TrueNAS evolves)
- Plugin is opinionated about NAS management workflows
- Larger plugin size but no runtime cost (markdown files are loaded on-demand)
