"""Phase 2: Test JSON manifest files for schema compliance."""

import json
import pytest


class TestPluginJson:

    def test_valid_json(self, plugin_root):
        data = json.loads((plugin_root / ".claude-plugin" / "plugin.json").read_text())
        assert isinstance(data, dict)

    def test_has_name(self, plugin_json):
        assert "name" in plugin_json
        assert isinstance(plugin_json["name"], str)

    def test_name_is_kebab_case(self, plugin_json):
        name = plugin_json["name"]
        assert name == name.lower()
        assert " " not in name
        assert all(c.isalnum() or c == "-" for c in name)

    def test_has_version(self, plugin_json):
        parts = plugin_json["version"].split(".")
        assert len(parts) == 3

    def test_has_description(self, plugin_json):
        assert len(plugin_json["description"]) > 10

    def test_has_author(self, plugin_json):
        assert "name" in plugin_json["author"]


class TestHooksJson:

    def test_valid_json(self, plugin_root):
        data = json.loads((plugin_root / "hooks" / "hooks.json").read_text())
        assert isinstance(data, dict)

    def test_has_hooks_key(self, hooks_json):
        assert "hooks" in hooks_json

    def test_pretooluse_hook_exists(self, hooks_json):
        assert "PreToolUse" in hooks_json["hooks"]
        assert len(hooks_json["hooks"]["PreToolUse"]) > 0

    def test_session_start_hook_exists(self, hooks_json):
        assert "SessionStart" in hooks_json["hooks"]

    def test_safety_hook_uses_plugin_root_variable(self, hooks_json):
        for event_hooks in hooks_json["hooks"].values():
            for group in event_hooks:
                for handler in group.get("hooks", []):
                    cmd = handler.get("command", "")
                    if "safety_check" in cmd:
                        assert "${CLAUDE_PLUGIN_ROOT}" in cmd

    def test_hook_handlers_have_type(self, hooks_json):
        for event_hooks in hooks_json["hooks"].values():
            for group in event_hooks:
                for handler in group.get("hooks", []):
                    assert "type" in handler


class TestMcpJson:

    def test_valid_json(self, plugin_root):
        data = json.loads((plugin_root / ".mcp.json").read_text())
        assert isinstance(data, dict)

    def test_has_mcpservers_key(self, mcp_json):
        assert "mcpServers" in mcp_json

    def test_truenas_server_defined(self, mcp_json):
        truenas_keys = [k for k in mcp_json["mcpServers"] if "truenas" in k.lower()]
        assert len(truenas_keys) > 0

    def test_server_has_command(self, mcp_json):
        for name, config in mcp_json["mcpServers"].items():
            assert "command" in config

    def test_server_uses_plugin_root(self, mcp_json):
        for name, config in mcp_json["mcpServers"].items():
            args_str = " ".join(str(a) for a in config.get("args", []))
            if "server/" in args_str or "main.py" in args_str:
                assert "${CLAUDE_PLUGIN_ROOT}" in args_str
