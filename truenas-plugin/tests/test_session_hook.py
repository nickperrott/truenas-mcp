"""Phase 5: Test session_context.sh SessionStart hook."""

import json
import subprocess
import os
import pathlib
import pytest

HOOK_PATH = pathlib.Path(__file__).parent.parent / "hooks" / "session_context.sh"


def run_hook(env_overrides: dict = None) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    # Clear any existing TRUENAS_ vars
    env = {k: v for k, v in env.items() if not k.startswith("TRUENAS_")}
    if env_overrides:
        env.update(env_overrides)

    stdin_data = json.dumps({
        "session_id": "test-session",
        "hook_event_name": "SessionStart",
    })
    return subprocess.run(
        ["bash", str(HOOK_PATH)],
        input=stdin_data,
        capture_output=True,
        text=True,
        timeout=15,
        env=env,
    )


class TestSessionContextOutput:

    def test_exits_zero(self):
        assert run_hook().returncode == 0

    def test_outputs_truenas_context(self):
        assert "truenas" in run_hook().stdout.lower()

    def test_mentions_tool_categories(self):
        stdout = run_hook().stdout.lower()
        assert any(word in stdout for word in ["pool", "snapshot", "share", "alert"])

    def test_mentions_safety(self):
        stdout = run_hook().stdout.lower()
        assert any(word in stdout for word in ["write", "caution", "confirm", "safety"])


class TestSessionContextWithEnv:

    def test_shows_transport_when_set(self):
        result = run_hook({"TRUENAS_TRANSPORT": "websocket"})
        assert result.returncode == 0
        assert "websocket" in result.stdout.lower()

    def test_handles_missing_env_gracefully(self):
        result = run_hook()
        assert result.returncode == 0
