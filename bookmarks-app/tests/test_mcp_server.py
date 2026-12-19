"""Tests for the MCP server's tools.

The tools normally call the API over the network. Here we hand them the
test client instead, so they talk to the app (and its fresh test database)
directly, with no server running.
"""
import asyncio
from contextlib import nullcontext

import pytest
from mcp.server.mcpserver.exceptions import ToolError

from mcp_server import server


@pytest.fixture
def tools(client, monkeypatch):
    # Swap the real HTTP client for the test client while each test runs.
    monkeypatch.setattr(server, "api", lambda: nullcontext(client))
    return server


def test_server_offers_five_tools():
    names = {tool.name for tool in asyncio.run(server.server.list_tools())}

    assert names == {
        "list_bookmarks", "search_bookmarks", "add_bookmark",
        "rename_bookmark", "delete_bookmark",
    }


def test_delete_is_marked_destructive():
    tools_by_name = {t.name: t for t in asyncio.run(server.server.list_tools())}

    assert tools_by_name["delete_bookmark"].annotations.destructive_hint is True
    assert tools_by_name["list_bookmarks"].annotations.read_only_hint is True


def test_add_then_list(tools):
    added = tools.add_bookmark(url="https://kubernetes.io/docs", title="Kubernetes")

    assert added["id"] == 1
    assert tools.list_bookmarks() == [added]


def test_add_rejects_bad_url(tools):
    with pytest.raises(ToolError, match="check the url"):
        tools.add_bookmark(url="hello", title="Bad")


def test_search_matches_title_or_url(tools):
    tools.add_bookmark(url="https://aws.amazon.com", title="AWS")
    tools.add_bookmark(url="https://kubernetes.io", title="Kubernetes")

    assert [b["title"] for b in tools.search_bookmarks("aws")] == ["AWS"]
    assert [b["title"] for b in tools.search_bookmarks("KUBER")] == ["Kubernetes"]
    assert tools.search_bookmarks("nothing") == []


def test_rename(tools):
    added = tools.add_bookmark(url="https://aws.amazon.com", title="AWS")

    renamed = tools.rename_bookmark(bookmark_id=added["id"], new_title="AWS Console")

    assert renamed["title"] == "AWS Console"


def test_rename_missing_bookmark(tools):
    with pytest.raises(ToolError, match="no bookmark with id 999"):
        tools.rename_bookmark(bookmark_id=999, new_title="x")


def test_delete(tools):
    added = tools.add_bookmark(url="https://aws.amazon.com", title="AWS")

    assert tools.delete_bookmark(bookmark_id=added["id"]) == f"Deleted bookmark {added['id']}"
    assert tools.list_bookmarks() == []


def test_delete_missing_bookmark(tools):
    with pytest.raises(ToolError, match="no bookmark with id 999"):
        tools.delete_bookmark(bookmark_id=999)