import pytest
from fastapi.testclient import TestClient
from src.api import main
from src.queries import community_queries

client = TestClient(main.app)

def test_health_and_page():
    assert client.get("/health").json() == {"status": "ok"}
    assert "Dubai Property Dashboard" in client.get("/").text

def test_bad_sort_rejected():
    with pytest.raises(ValueError):
        community_queries.list_communities("price; DROP TABLE x")
    assert client.get("/api/communities?sort=bogus").status_code == 422

def test_chat_rate_limit(monkeypatch):
    monkeypatch.setattr(main, "answer", lambda *a: {"answer": "ok", "tools_used": []})
    main.HITS.clear()
    codes = [client.post("/api/chat", json={"question": "hi"}).status_code for _ in range(main.CHAT_LIMIT + 1)]
    assert codes[:-1] == [200] * main.CHAT_LIMIT and codes[-1] == 429
