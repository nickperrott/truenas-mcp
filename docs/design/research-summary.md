# Research Summary — TrueNAS MCP Agent

Research conducted prior to implementation to evaluate options, risks, and architecture.

## Landscape Analysis

### Existing TrueNAS MCP Servers

| Project | Language | API | Tools | Limitation |
|---------|----------|-----|-------|------------|
| dkimot/truenas-mcp | Python | REST | Read-only | Deprecated API |
| sstehnern/truenas-mcp | TypeScript | REST | Full CRUD | Deprecated API |
| jmagar/truenas-mcp | TypeScript | REST | Basic | Deprecated API |

All three depend on the REST API v2.0, which was deprecated in TrueNAS 25.04 and removed in 26.04.

### TrueNAS API Transition

- **REST API v2.0**: HTTP-based, well-documented. Deprecated 25.04, removed 26.04.
- **WebSocket JSON-RPC 2.0**: Persistent connection to `ws://host/api/current`. The only supported API going forward.
- **midclt CLI**: Local CLI on TrueNAS boxes. Uses Unix socket with JSON-RPC 2.0. Works on all versions.

### MCP Ecosystem (as of 2026-02)

- 5,700+ community MCP servers
- SDKs for 10+ languages (Python, TypeScript, Go, Rust, Java, etc.)
- Two packaging formats for Claude:
  - **Desktop Extensions** (`.mcpb`): One-click install for Claude Desktop
  - **Claude Code Plugins**: Commands, agents, hooks, skills for Claude Code CLI

## Risk Assessment

### Operational Risks

| Risk | Severity | Mitigation |
|------|----------|------------|
| AI destroys ZFS pool | Critical | Three-tier safety model blocks destructive ops (ADR-0004) |
| AI deletes datasets/snapshots | Critical | Pattern-based denial in safety hook |
| AI modifies share permissions | High | Write ops require user confirmation |
| API key exposure | High | Keychain storage in .mcpb, env vars in CLI |
| SSH key compromise | High | Dedicated service account, key-based auth only |
| Wrong server targeted | Medium | Session context hook shows connection info |

### Technical Risks

| Risk | Severity | Mitigation |
|------|----------|------------|
| truenas_api_client is sync | Medium | asyncio.to_thread() wrapping (ADR-0007) |
| API changes in future TrueNAS | Medium | Dual backend provides fallback (ADR-0003) |
| REST API removal | High | Already using WebSocket API (ADR-0002) |

## Options Evaluated

### MCP Server Approach
- **Option A**: Fork existing server — rejected (all use deprecated REST API)
- **Option B**: Build custom — selected (future-proof, dual backend)

### Plugin Scope
- **Option 1**: Minimal (MCP only) — rejected (no guided workflows)
- **Option 2**: Standard (3 commands + hook) — rejected (insufficient coverage)
- **Option 3**: Full (7 commands + 4 agents + 2 hooks + skill) — selected

### Complementary Tools

**OpenClaw** was evaluated as a complementary platform:
- Always-on agent that could run on NAS hardware
- Can consume our MCP server via its MCP adapter
- Provides multi-channel access (WhatsApp, Telegram)
- No existing TrueNAS/ZFS skills in its ecosystem (5,700+ skills)
- Our MCP server is the reusable core — works in both Claude Code and OpenClaw contexts
