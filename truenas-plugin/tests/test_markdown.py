"""Phase 3: Test markdown files for correct YAML frontmatter."""

import pathlib
import yaml
import pytest


def parse_frontmatter(md_path: pathlib.Path) -> dict:
    content = md_path.read_text()
    if not content.startswith("---"):
        return {}
    parts = content.split("---", 2)
    if len(parts) < 3:
        return {}
    return yaml.safe_load(parts[1]) or {}


def get_body(md_path: pathlib.Path) -> str:
    content = md_path.read_text()
    if not content.startswith("---"):
        return content
    parts = content.split("---", 2)
    return parts[2] if len(parts) >= 3 else ""


COMMAND_FILES = [
    "commands/nas-health.md",
    "commands/nas-snapshot.md",
    "commands/nas-capacity.md",
    "commands/nas-share-audit.md",
    "commands/nas-scrub-review.md",
    "commands/nas-setup.md",
    "commands/nas-troubleshoot.md",
]

AGENT_FILES = [
    "agents/pool-investigator.md",
    "agents/storage-planner.md",
    "agents/share-auditor.md",
    "agents/log-analyzer.md",
]


class TestCommandFrontmatter:

    @pytest.mark.parametrize("cmd_path", COMMAND_FILES)
    def test_has_frontmatter(self, plugin_root, cmd_path):
        fm = parse_frontmatter(plugin_root / cmd_path)
        assert fm, f"{cmd_path} has no YAML frontmatter"

    @pytest.mark.parametrize("cmd_path", COMMAND_FILES)
    def test_has_description(self, plugin_root, cmd_path):
        fm = parse_frontmatter(plugin_root / cmd_path)
        assert "description" in fm
        assert len(fm["description"]) > 10

    @pytest.mark.parametrize("cmd_path", COMMAND_FILES)
    def test_body_not_empty(self, plugin_root, cmd_path):
        body = get_body(plugin_root / cmd_path)
        assert body.strip(), f"{cmd_path} has no body content"

    @pytest.mark.parametrize("cmd_path", COMMAND_FILES)
    def test_body_references_truenas_tools(self, plugin_root, cmd_path):
        body = get_body(plugin_root / cmd_path)
        truenas_tools = [
            "list_pools", "list_datasets", "list_snapshots",
            "list_smb_shares", "list_nfs_shares", "get_alerts",
            "get_disk_health", "get_system_info",
            "create_snapshot", "dismiss_alert",
            "midclt", "zfs", "zpool",
        ]
        found = [t for t in truenas_tools if t in body]
        assert len(found) > 0, f"{cmd_path} should reference TrueNAS tools"


class TestAgentFrontmatter:

    @pytest.mark.parametrize("agent_path", AGENT_FILES)
    def test_has_frontmatter(self, plugin_root, agent_path):
        fm = parse_frontmatter(plugin_root / agent_path)
        assert fm, f"{agent_path} has no YAML frontmatter"

    @pytest.mark.parametrize("agent_path", AGENT_FILES)
    def test_has_name(self, plugin_root, agent_path):
        fm = parse_frontmatter(plugin_root / agent_path)
        assert "name" in fm

    @pytest.mark.parametrize("agent_path", AGENT_FILES)
    def test_has_description(self, plugin_root, agent_path):
        fm = parse_frontmatter(plugin_root / agent_path)
        assert "description" in fm
        assert len(fm["description"]) > 20

    @pytest.mark.parametrize("agent_path", AGENT_FILES)
    def test_name_matches_filename(self, plugin_root, agent_path):
        fm = parse_frontmatter(plugin_root / agent_path)
        expected_name = pathlib.Path(agent_path).stem
        assert fm["name"] == expected_name


class TestSkillFrontmatter:

    def test_skill_has_frontmatter(self, plugin_root):
        fm = parse_frontmatter(plugin_root / "skills" / "truenas-knowledge" / "SKILL.md")
        assert fm

    def test_skill_has_name(self, plugin_root):
        fm = parse_frontmatter(plugin_root / "skills" / "truenas-knowledge" / "SKILL.md")
        assert fm["name"] == "truenas-knowledge"

    def test_skill_has_description(self, plugin_root):
        fm = parse_frontmatter(plugin_root / "skills" / "truenas-knowledge" / "SKILL.md")
        assert "description" in fm

    def test_skill_body_has_zfs_knowledge(self, plugin_root):
        body = get_body(plugin_root / "skills" / "truenas-knowledge" / "SKILL.md")
        keywords = ["ZFS", "pool", "dataset", "snapshot", "scrub", "TrueNAS"]
        found = [kw for kw in keywords if kw.lower() in body.lower()]
        assert len(found) >= 3
