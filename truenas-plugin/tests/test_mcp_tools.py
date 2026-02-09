"""Phase 6: Test MCP server tool helper functions."""

import sys
import pathlib
import pytest

# Add the repo root to sys.path so we can import server modules
REPO_ROOT = pathlib.Path(__file__).parent.parent.parent
sys.path.insert(0, str(REPO_ROOT))

from server.tools.storage import _summarize_topology, _get_prop


class TestSummarizeTopology:

    def test_empty(self):
        assert _summarize_topology({}) == {}

    def test_single_data_vdev(self):
        assert _summarize_topology({"data": [{"type": "mirror"}]}) == {"data": 1}

    def test_multiple_vdev_types(self):
        topo = {"data": [1, 2], "cache": [1], "log": [], "spare": [1]}
        result = _summarize_topology(topo)
        assert result == {"data": 2, "cache": 1, "spare": 1}

    def test_empty_lists_excluded(self):
        topo = {"data": [1], "cache": [], "log": [], "spare": [], "special": [], "dedup": []}
        assert _summarize_topology(topo) == {"data": 1}


class TestGetProp:

    def test_flat_value(self):
        assert _get_prop({"compression": "lz4"}, "compression") == "lz4"

    def test_nested_parsed(self):
        assert _get_prop({"used": {"parsed": 1073741824}}, "used") == 1073741824

    def test_nested_rawvalue(self):
        assert _get_prop({"used": {"rawvalue": "1G"}}, "used") == "1G"

    def test_nested_value(self):
        assert _get_prop({"quota": {"value": "none"}}, "quota") == "none"

    def test_missing_key(self):
        assert _get_prop({}, "compression") is None
