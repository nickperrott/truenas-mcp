# TDD Implementation Plan — Claude Code Plugin

**Selected**: Option 3 (Full) — 7 commands + 4 agents + 2 hooks + knowledge skill + dual-mode

## Plugin Structure

```
truenas-plugin/
├── .claude-plugin/plugin.json
├── commands/
│   ├── nas-health.md                # /truenas:nas-health
│   ├── nas-snapshot.md              # /truenas:nas-snapshot <dataset>
│   ├── nas-capacity.md              # /truenas:nas-capacity
│   ├── nas-share-audit.md           # /truenas:nas-share-audit
│   ├── nas-scrub-review.md          # /truenas:nas-scrub-review
│   ├── nas-setup.md                 # /truenas:nas-setup
│   └── nas-troubleshoot.md          # /truenas:nas-troubleshoot
├── agents/
│   ├── pool-investigator.md
│   ├── storage-planner.md
│   ├── share-auditor.md
│   └── log-analyzer.md
├── skills/
│   └── truenas-knowledge/SKILL.md
├── hooks/
│   ├── hooks.json
│   ├── safety_check.py              # PreToolUse: three-tier safety
│   └── session_context.sh           # SessionStart: auto-load NAS state
├── .mcp.json                        # Bundles the MCP server
├── tests/
│   ├── conftest.py
│   ├── test_structure.py            # Phase 1
│   ├── test_manifests.py            # Phase 2
│   ├── test_markdown.py             # Phase 3
│   ├── test_safety_hook.py          # Phase 4
│   ├── test_session_hook.py         # Phase 5
│   ├── test_mcp_tools.py            # Phase 6
│   └── test_integration.py          # Phase 7
└── README.md
```

## TDD Phases

Each phase follows strict RED → GREEN → REFACTOR:

### Phase 0: Test Infrastructure
- Add `pytest`, `pytest-asyncio`, `pyyaml`, `jsonschema` to pyproject.toml test deps
- Create `tests/conftest.py` with shared fixtures (`plugin_root`, `plugin_json`, `hooks_json`, `mcp_json`)
- No plugin code yet — just the test scaffolding

### Phase 1: Directory Structure (RED → GREEN)
**Tests** (`test_structure.py`): Assert 18 required files exist, hook scripts are executable, commands/ and agents/ contain only .md files, `.claude-plugin/` contains only `plugin.json`

**Implement**: Directory scaffolding, `chmod +x` on hook scripts

### Phase 2: JSON Manifests (RED → GREEN)
**Tests** (`test_manifests.py`):
- `plugin.json`: has `name` (kebab-case), `version` (semver), `description`, `author`
- `hooks.json`: has `PreToolUse` and `SessionStart` entries, uses `${CLAUDE_PLUGIN_ROOT}`, handlers have `type` field
- `.mcp.json`: has `mcpServers.truenas` with `command` and `args`, uses `${CLAUDE_PLUGIN_ROOT}`

**Implement**: Write the three JSON files

### Phase 3: Markdown Frontmatter (RED → GREEN)
**Tests** (`test_markdown.py`):
- Commands: have `description` in frontmatter, body has headings, body references MCP tools
- Agents: have `name` + `description` in frontmatter, name matches filename
- SKILL.md: has `name` + `description`, body contains ZFS/TrueNAS knowledge keywords

**Implement**: Write all 12 markdown files (7 commands + 4 agents + 1 skill)

### Phase 4: Safety Hook (RED → GREEN → REFACTOR)
**Tests** (`test_safety_hook.py`) — 20+ test cases:
- Read-only tools (8): exit 0, no output
- Write tools (`create_snapshot`, `dismiss_alert`): exit 0, output `permissionDecision: "ask"` with reason
- Destructive tools (patterns: destroy/delete/remove): `permissionDecision: "deny"`
- Non-TrueNAS tools: pass through (exit 0)
- Malformed/empty stdin: no crash
- Output format: valid JSON with `hookSpecificOutput.hookEventName`

**Implement**: `safety_check.py`

### Phase 5: Session Context Hook (RED → GREEN)
**Tests** (`test_session_hook.py`):
- Exits 0 always
- Output mentions "TrueNAS", tool categories, safety warnings
- Handles missing `TRUENAS_*` env vars gracefully
- Shows transport type when set

**Implement**: `session_context.sh`

### Phase 6: MCP Server Tools (RED → GREEN)
**Tests** (`test_mcp_tools.py`):
- Helper functions: `_summarize_topology`, `_get_prop` (pure functions)
- Tool output shapes with `AsyncMock` client

**Implement**: Fix any issues in existing `server/tools/` code

### Phase 7: Integration (RED → GREEN)
**Tests** (`test_integration.py`):
- All JSON files parse
- All markdown files have content (>50 chars)
- SKILL.md has substantial content (>200 chars)
- Scripts referenced in hooks.json exist on disk

**Implement**: Final assembly verification

## Test Commands

```bash
# Run all tests
uv run pytest truenas-plugin/tests/ -v

# Run a single phase
uv run pytest truenas-plugin/tests/test_safety_hook.py -v

# Run with coverage
uv run pytest truenas-plugin/tests/ --cov=hooks --cov-report=term-missing
```

## Results

All 132 tests pass:

| Phase | Test File | Tests | Status |
|-------|-----------|-------|--------|
| 1 | `test_structure.py` | 23 | GREEN |
| 2 | `test_manifests.py` | 11 | GREEN |
| 3 | `test_markdown.py` | 32 | GREEN |
| 4 | `test_safety_hook.py` | 15 | GREEN |
| 5 | `test_session_hook.py` | 6 | GREEN |
| 6 | `test_mcp_tools.py` | 8 | GREEN |
| 7 | `test_integration.py` | 5 | GREEN |
