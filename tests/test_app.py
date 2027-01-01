from fastapi.testclient import TestClient
import tools
from main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ask_rejects_too_long_question():
    response = client.post("/ask", json={"question": "a" * 501})
    assert response.status_code == 422


def test_team_stats(monkeypatch):
    fake_matches = [
        {"team1": "FC Barcelona", "team2": "Real Madrid", "team1Score": 1, "team2Score": 3},
        {"team1": "Paris Saint-Germain", "team2": "FC Barcelona", "team1Score": 2, "team2Score": 3},
        {"team1": "FC Barcelona", "team2": "Arsenal FC", "team1Score": 2, "team2Score": 2},
    ]
    monkeypatch.setattr(tools, "get_recent_matches", lambda team_name, limit=5: fake_matches)

    stats = tools.get_team_stats("FC Barcelona")

    assert stats["played"] == 3
    assert stats["wins"] == 1
    assert stats["draws"] == 1
    assert stats["losses"] == 1
    assert stats["goals_for"] == 6
    assert stats["goals_against"] == 7