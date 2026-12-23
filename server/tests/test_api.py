from pathlib import Path

from fastapi.testclient import TestClient

from app.main import PAIRS, create_app


def test_seed_and_ratings_survive_restart(tmp_path: Path):
    db_path = tmp_path / "cards.sqlite3"

    for _ in range(2):
        with TestClient(create_app(db_path)) as client:
            response = client.get("/api/cards")
            assert response.status_code == 200
            cards = response.json()
            assert [(card["english"], card["korean"]) for card in cards] == list(PAIRS)
            assert [card["position"] for card in cards] == list(range(1, 11))

    with TestClient(create_app(db_path)) as client:
        card_id = client.get("/api/cards").json()[0]["id"]
        assert client.put(f"/api/cards/{card_id}/difficulty", json={"difficulty": "easy"}).json()["difficulty"] == "easy"
        assert client.put(f"/api/cards/{card_id}/difficulty", json={"difficulty": "difficult"}).json()["difficulty"] == "difficult"
        assert client.put("/api/cards/999/difficulty", json={"difficulty": "easy"}).status_code == 404
        assert client.put(f"/api/cards/{card_id}/difficulty", json={"difficulty": "other"}).status_code == 422

    with TestClient(create_app(db_path)) as client:
        assert client.get("/api/cards").json()[0]["difficulty"] == "difficult"


def test_development_cors(tmp_path: Path):
    with TestClient(create_app(tmp_path / "cards.sqlite3")) as client:
        response = client.get("/api/cards", headers={"Origin": "http://localhost:5173"})
        assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
