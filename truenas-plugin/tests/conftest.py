"""Shared test fixtures for TrueNAS Claude Code plugin tests."""

import json
import pathlib

import pytest

PLUGIN_ROOT = pathlib.Path(__file__).parent.parent


@pytest.fixture
def plugin_root():
    """Return the absolute path to the plugin root directory."""
    return PLUGIN_ROOT


@pytest.fixture
def plugin_json(plugin_root):
    """Load and return parsed plugin.json."""
    path = plugin_root / ".claude-plugin" / "plugin.json"
    return json.loads(path.read_text())


@pytest.fixture
def hooks_json(plugin_root):
    """Load and return parsed hooks/hooks.json."""
    path = plugin_root / "hooks" / "hooks.json"
    return json.loads(path.read_text())


@pytest.fixture
def mcp_json(plugin_root):
    """Load and return parsed .mcp.json."""
    path = plugin_root / ".mcp.json"
    return json.loads(path.read_text())
