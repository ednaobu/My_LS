"""MCP server for the Bookmarks API.

It gives an AI assistant (such as Claude) tools for managing bookmarks.
Each tool simply calls the Bookmarks API over HTTP, the same way the website does.
"""
import os
import secrets

import httpx2
import uvicorn

import httpx2
import uvicorn
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

# Where the Bookmarks API is running. Change it with an environment variable.
API_URL = os.environ.get("BOOKMARKS_API_URL", "http://localhost:8000")
# The secret a client must send to use the server over HTTP. Never put it in code.
MCP_AUTH_TOKEN = os.environ.get("MCP_AUTH_TOKEN")

server = MCPServer(
    name="bookmarks",
    instructions="Tools for managing the user's saved bookmarks (links with titles).",
)


def api():
    """A small HTTP client pointed at the Bookmarks API."""
    return httpx2.Client(base_url=API_URL, timeout=10)


@server.tool(annotations=ToolAnnotations(read_only_hint=True))
def list_bookmarks() -> list[dict]:
    """List every saved bookmark, with its id, title and url."""
    with api() as client:
        response = client.get("/bookmarks")
        response.raise_for_status()
        return response.json()


@server.tool(annotations=ToolAnnotations(read_only_hint=True))
def search_bookmarks(query: str) -> list[dict]:
    """Find bookmarks whose title or url contains the query (not case-sensitive)."""
    query = query.lower()
    return [
        b for b in list_bookmarks()
        if query in b["title"].lower() or query in b["url"].lower()
    ]


@server.tool()
def add_bookmark(url: str, title: str) -> dict:
    """Save a new bookmark. The url must be a full web address, like https://example.com."""
    with api() as client:
        response = client.post("/bookmarks", json={"url": url, "title": title})
        if response.status_code == 422:
            raise ToolError(f"The API rejected that bookmark; check the url: {url}")
        response.raise_for_status()
        return response.json()


@server.tool()
def rename_bookmark(bookmark_id: int, new_title: str) -> dict:
    """Change the title of an existing bookmark."""
    with api() as client:
        response = client.put(f"/bookmarks/{bookmark_id}", json={"title": new_title})
        if response.status_code == 404:
            raise ToolError(f"There is no bookmark with id {bookmark_id}")
        response.raise_for_status()
        return response.json()


@server.tool(annotations=ToolAnnotations(destructive_hint=True))
def delete_bookmark(bookmark_id: int) -> str:
    """Delete a bookmark for good. Ask the user to confirm before using this."""
    with api() as client:
        response = client.delete(f"/bookmarks/{bookmark_id}")
        if response.status_code == 404:
            raise ToolError(f"There is no bookmark with id {bookmark_id}")
        response.raise_for_status()
        return f"Deleted bookmark {bookmark_id}"


class RequireToken:
    """Turn away any HTTP request that doesn't carry the right secret token."""

    def __init__(self, app, token):
        self.app = app
        self.expected = f"Bearer {token}".encode()

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            sent = dict(scope["headers"]).get(b"authorization", b"")
            if not secrets.compare_digest(sent, self.expected):
                await send({
                    "type": "http.response.start",
                    "status": 401,
                    "headers": [(b"content-type", b"text/plain")],
                })
                await send({"type": "http.response.body", "body": b"Missing or wrong token"})
                return
        await self.app(scope, receive, send)


def http_app():
    """The MCP server as a web app, protected by a token."""
    if not MCP_AUTH_TOKEN:
        raise SystemExit("Set MCP_AUTH_TOKEN before running over HTTP.")
    return RequireToken(server.streamable_http_app(host="0.0.0.0"), MCP_AUTH_TOKEN)


if __name__ == "__main__":
    if os.environ.get("MCP_TRANSPORT") == "http":
        uvicorn.run(http_app(), host="0.0.0.0", port=9000)  # for containers and the cloud
    else:
        server.run()  # talks to the AI assistant over stdin/stdout