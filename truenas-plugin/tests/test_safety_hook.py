"""Phase 4: Test the safety_check.py PreToolUse hook."""

import json
import subprocess
import pathlib
import pytest

HOOK_PATH = pathlib.Path(__file__).parent.parent / "hooks" / "safety_check.py"


def run_hook(tool_name: str, tool_input: dict = None) -> subprocess.CompletedProcess:
    stdin_data = json.dumps({
        "session_id": "test-session",
        "hook_event_name": "PreToolUse",
        "tool_name": tool_name,
        "tool_input": tool_input or {},
    })
    return subprocess.run(
        ["python3", str(HOOK_PATH)],
        input=stdin_data,
        capture_output=True,
        text=True,
        timeout=10,
    )


class TestReadOnlyToolsAllowed:

    @pytest.mark.parametrize("tool_name", [
        "mcp__truenas__list_pools",
        "mcp__truenas__list_datasets",
        "mcp__truenas__list_snapshots",
        "mcp__truenas__list_smb_shares",
        "mcp__truenas__list_nfs_shares",
        "mcp__truenas__get_alerts",
        "mcp__truenas__get_disk_health",
        "mcp__truenas__get_system_info",
    ])
    def test_exits_zero(self, tool_name):
        result = run_hook(tool_name)
        assert result.returncode == 0

    @pytest.mark.parametrize("tool_name", [
        "mcp__truenas__list_pools",
        "mcp__truenas__get_system_info",
    ])
    def test_no_decision_output(self, tool_name):
        result = run_hook(tool_name)
        assert result.stdout.strip() == ""


class TestWriteToolsRequireConfirmation:

    def test_create_snapshot_asks_user(self):
        result = run_hook("mcp__truenas__create_snapshot", {"dataset": "tank/data", "name": "test"})
        assert result.returncode == 0
        output = json.loads(result.stdout)
        assert output["hookSpecificOutput"]["permissionDecision"] == "ask"

    def test_create_snapshot_includes_reason(self):
        result = run_hook("mcp__truenas__create_snapshot", {"dataset": "tank/data", "name": "test"})
        output = json.loads(result.stdout)
        reason = output["hookSpecificOutput"]["permissionDecisionReason"]
        assert "snapshot" in reason.lower() or "write" in reason.lower()

    def test_dismiss_alert_asks_user(self):
        result = run_hook("mcp__truenas__dismiss_alert", {"alert_id": "abc"})
        assert result.returncode == 0
        output = json.loads(result.stdout)
        assert output["hookSpecificOutput"]["permissionDecision"] == "ask"


class TestDestructiveToolsBlocked:

    @pytest.mark.parametrize("tool_name", [
        "mcp__truenas__pool_destroy",
        "mcp__truenas__dataset_delete",
        "mcp__truenas__snapshot_delete",
        "mcp__truenas__share_remove",
    ])
    def test_destructive_tool_denied(self, tool_name):
        result = run_hook(tool_name)
        assert result.returncode == 0
        output = json.loads(result.stdout)
        assert output["hookSpecificOutput"]["permissionDecision"] == "deny"


class TestNonTrueNasToolsPassThrough:

    @pytest.mark.parametrize("tool_name", [
        "Bash",
        "Read",
        "Write",
        "mcp__other__some_tool",
    ])
    def test_non_truenas_tool_allowed(self, tool_name):
        result = run_hook(tool_name)
        assert result.returncode == 0
        assert result.stdout.strip() == ""


class TestEdgeCases:

    def test_malformed_stdin(self):
        proc = subprocess.run(
            ["python3", str(HOOK_PATH)],
            input="not valid json",
            capture_output=True, text=True, timeout=10,
        )
        assert proc.returncode == 0

    def test_empty_stdin(self):
        proc = subprocess.run(
            ["python3", str(HOOK_PATH)],
            input="",
            capture_output=True, text=True, timeout=10,
        )
        assert proc.returncode == 0

    def test_output_is_valid_json(self):
        result = run_hook("mcp__truenas__create_snapshot", {"dataset": "tank", "name": "s"})
        if result.stdout.strip():
            json.loads(result.stdout)
