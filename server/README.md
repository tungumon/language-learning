# Flashcard API

From the repository root, install the pinned service dependencies and start the API:

```powershell
python -m pip install -r server/requirements.txt
python -m uvicorn app.main:app --app-dir server --host 127.0.0.1 --port 8000
```

The service creates `server/flashcards.sqlite3` on first startup and seeds the 10 cards. Subsequent starts keep ratings. Set `FLASHCARD_DB` to another SQLite path to use a different file. Set `CLIENT_ORIGIN` to the client's origin if it differs from `http://localhost:5173`.

API routes:

- `GET /api/cards` returns cards in deck order with `id`, `position`, `english`, `korean`, and current `difficulty` (`null`, `easy`, or `difficult`).
- `PUT /api/cards/{id}/difficulty` accepts JSON such as `{"difficulty":"easy"}` or `{"difficulty":"difficult"}` and returns the updated card. Unknown cards return 404; invalid choices return 422.

To run the API checks from the repository root, install `pytest` and `httpx`, then run `python -m pytest server/tests` with `PYTHONPATH=server` (or run from `server` with `python -m pytest tests`).
