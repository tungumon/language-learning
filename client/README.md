# Flashcard client

The TypeScript client uses types generated from the running FastAPI service at `http://127.0.0.1:8000/openapi.json`. After changing a backend route or model, restart the API, run `npm run generate:api` in this directory, and include the updated `src/api/schema.d.ts` with the change. Run `npm run build` to type-check the client and build it with Vite.

Start the API as described in `server/README.md`. Then run:

```powershell
cd client
npm ci
npm run dev
```

Open `http://localhost:5173`. The client calls `http://localhost:8000` by default. To use another API address, set `VITE_API_BASE_URL` before starting Vite.

The first card shows its English word. Click the card to reveal Korean and choose Easy or Difficult. After a successful save, the next English card appears. Flip the card again to return to English without rating. A failed save keeps the card in place for retry. After the tenth card, choose **Start again** to review from the beginning; saved ratings remain in SQLite. Reloading the page also starts at the first card.
