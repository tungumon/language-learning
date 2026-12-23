# Word by Word

With Docker running, start the two containers from the project root:

```sh
docker compose up --build -d
```

By default, the flashcard app opens at [localhost port 8080](http://127.0.0.1:8080/). Nginx serves the compiled React app and sends `/api/` requests to FastAPI on the Compose network.

To share the app on your LAN, set `FLASHCARD_BIND_IP` in the project root's `.env` file to your computer's LAN IPv4 address. Run `docker compose up -d --wait`, then open port 8080 at that address from a device on the same network. Everyone who can reach the app shares the same deck and ratings.

The Docker setup starts with a fresh deck in the `flashcard-data` volume. Ratings in that volume survive `docker compose down` and subsequent starts. The separate local development database is at `server/flashcards.sqlite3`.

Use `docker compose logs -f` to follow both services and `docker compose down` to stop them.
