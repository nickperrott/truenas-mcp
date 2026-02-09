"""Phase 1: Test that the plugin directory structure matches Claude Code requirements."""

import pathlib
import pytest

REQUIRED_FILES = [
    ".claude-plugin/plugin.json",
    "commands/nas-health.md",
    "commands/nas-snapshot.md",
    "commands/nas-capacity.md",
    "commands/nas-share-audit.md",
    "commands/nas-scrub-review.md",
    "commands/nas-setup.md",
    "commands/nas-troubleshoot.md",
    "agents/pool-investigator.md",
    "agents/storage-planner.md",
    "agents/share-auditor.md",
    "agents/log-analyzer.md",
    "skills/truenas-knowledge/SKILL.md",
    "hooks/hooks.json",
    "hooks/safety_check.py",
    "hooks/session_context.sh",
    ".mcp.json",
    "README.md",
]


class TestPluginStructure:

    @pytest.mark.parametrize("relative_path", REQUIRED_FILES)
    def test_required_file_exists(self, plugin_root, relative_path):
        path = plugin_root / relative_path
        assert path.exists(), f"Required file missing: {relative_path}"

    def test_claude_plugin_dir_only_contains_plugin_json(self, plugin_root):
        claude_plugin_dir = plugin_root / ".claude-plugin"
        contents = list(claude_plugin_dir.iterdir())
        assert len(contents) == 1
        assert contents[0].name == "plugin.json"

    def test_safety_check_is_executable(self, plugin_root):
        path = plugin_root / "hooks" / "safety_check.py"
        assert path.stat().st_mode & 0o111, "safety_check.py must be executable"

    def test_session_context_is_executable(self, plugin_root):
        path = plugin_root / "hooks" / "session_context.sh"
        assert path.stat().st_mode & 0o111, "session_context.sh must be executable"

    def test_commands_directory_has_only_markdown(self, plugin_root):
        for f in (plugin_root / "commands").iterdir():
            assert f.suffix == ".md", f"Non-markdown file in commands/: {f.name}"

    def test_agents_directory_has_only_markdown(self, plugin_root):
        for f in (plugin_root / "agents").iterdir():
            assert f.suffix == ".md", f"Non-markdown file in agents/: {f.name}"
