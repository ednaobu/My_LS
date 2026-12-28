"""Tests for the Bookmarks API.

Each test follows the same shape:
    Arrange  - set things up
    Act      - call the API
    Assert   - check what came back
"""


def make_bookmark(client, url="https://example.com", title="Example"):
    response = client.post("/bookmarks", json={"url": url, "title": title})
    assert response.status_code == 201
    return response.json()


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_starts_empty(client):
    assert client.get("/bookmarks").json() == []


def test_create_bookmark(client):
    response = client.post(
        "/bookmarks", json={"url": "https://docs.docker.com", "title": "Docker docs"}
    )

    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["title"] == "Docker docs"
    assert body["url"].startswith("https://docs.docker.com")


def test_list_returns_all_in_order(client):
    make_bookmark(client, title="First")
    make_bookmark(client, title="Second")

    titles = [b["title"] for b in client.get("/bookmarks").json()]

    assert titles == ["First", "Second"]


def test_get_one_bookmark(client):
    created = make_bookmark(client, title="Find me")

    response = client.get(f"/bookmarks/{created['id']}")

    assert response.status_code == 200
    assert response.json()["title"] == "Find me"


def test_get_missing_bookmark_returns_404(client):
    response = client.get("/bookmarks/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Bookmark not found"}


def test_rejects_invalid_url(client):
    response = client.post("/bookmarks", json={"url": "not a url", "title": "Bad"})

    assert response.status_code == 422
    assert client.get("/bookmarks").json() == []  # nothing was saved


def test_rejects_missing_title(client):
    response = client.post("/bookmarks", json={"url": "https://example.com"})

    assert response.status_code == 422


def test_delete_bookmark(client):
    created = make_bookmark(client)

    response = client.delete(f"/bookmarks/{created['id']}")

    assert response.status_code == 204
    assert client.get(f"/bookmarks/{created['id']}").status_code == 404


def test_delete_missing_bookmark_returns_404(client):
    assert client.delete("/bookmarks/999").status_code == 404


def test_update_bookmark(client):
    created = make_bookmark(client, title="Old title")

    response = client.put(
        f"/bookmarks/{created['id']}", json={"title": "New title"}
    )

    assert response.status_code == 200
    assert response.json()["title"] == "New title"
    assert client.get(f"/bookmarks/{created['id']}").json()["title"] == "New title"


def test_update_missing_bookmark_returns_404(client):
    response = client.put("/bookmarks/999", json={"title": "Missing"})

    assert response.status_code == 404
    assert response.json() == {"detail": "Bookmark not found"}


def test_each_test_gets_a_fresh_database(client):
    # If databases leaked between tests, earlier tests' bookmarks would show up here.
    assert client.get("/bookmarks").json() == []
