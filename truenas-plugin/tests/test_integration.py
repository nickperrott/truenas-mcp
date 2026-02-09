"""Phase 7: Integration tests for full plugin assembly."""

import json
import pathlib
import pytest


class TestAllJsonFilesValid:

    def test_all_json_files_parse(self, plugin_root):
        for json_file in plugin_root.rglob("*.json"):
            if ".git" in str(json_file) or "tests" in str(json_file):
                continue
            try:
                json.loads(json_file.read_text())
            except json.JSONDecodeError as e:
                pytest.fail(f"Invalid JSON in {json_file.relative_to(plugin_root)}: {e}")


class TestMarkdownContent:

    def test_all_commands_have_content(self, plugin_root):
        for md in (plugin_root / "commands").glob("*.md"):
            content = md.read_text().strip()
            assert len(content) > 50, f"{md.name} is too short ({len(content)} chars)"

    def test_all_agents_have_content(self, plugin_root):
        for md in (plugin_root / "agents").glob("*.md"):
            content = md.read_text().strip()
            assert len(content) > 50, f"{md.name} is too short ({len(content)} chars)"

    def test_skill_has_substantial_content(self, plugin_root):
        skill = plugin_root / "skills" / "truenas-knowledge" / "SKILL.md"
        assert len(skill.read_text()) > 200


class TestHooksReferenceExistingScripts:

    def test_all_hook_scripts_exist(self, plugin_root, hooks_json):
        for event_hooks in hooks_json.get("hooks", {}).values():
            for group in event_hooks:
                for handler in group.get("hooks", []):
                    cmd = handler.get("command", "")
                    local_cmd = cmd.replace("${CLAUDE_PLUGIN_ROOT}", str(plugin_root))
                    script_path = pathlib.Path(local_cmd.split()[0])
                    if str(script_path).startswith(str(plugin_root)):
                        assert script_path.exists(), f"Missing script: {cmd}"
