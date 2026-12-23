from contextlib import asynccontextmanager
from pathlib import Path
import os
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import URL, create_engine, event, select
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import Session

from .models import Base, Flashcard, Rating


DEFAULT_DATABASE = Path(__file__).resolve().parent.parent / "flashcards.sqlite3"
PAIRS = (
    ("book", "책"),
    ("water", "물"),
    ("house", "집"),
    ("school", "학교"),
    ("friend", "친구"),
    ("food", "음식"),
    ("apple", "사과"),
    ("cat", "고양이"),
    ("dog", "개"),
    ("sun", "태양"),
)


Difficulty = Literal["easy", "difficult"]


class DifficultyUpdate(BaseModel):
    difficulty: Difficulty


class Card(BaseModel):
    id: int
    position: int
    english: str
    korean: str
    difficulty: Difficulty | None


def create_app(database_path: Path | None = None) -> FastAPI:
    db_path = database_path or Path(os.environ.get("FLASHCARD_DB", DEFAULT_DATABASE))

    engine = create_engine(URL.create("sqlite", database=str(db_path)))

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _):
        connection.execute("PRAGMA foreign_keys = ON")

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        db_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            Base.metadata.create_all(engine)
            with Session(engine) as db, db.begin():
                db.execute(insert(Flashcard).on_conflict_do_nothing(), [
                    dict(id=i, position=i, english=english, korean=korean)
                    for i, (english, korean) in enumerate(PAIRS, 1)
                ])
            yield
        finally:
            engine.dispose()

    app = FastAPI(title="Flashcard API", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[os.environ.get("CLIENT_ORIGIN", "http://localhost:5173"), "http://127.0.0.1:5173"],
        allow_methods=["GET", "PUT"],
        allow_headers=["Content-Type"],
    )

    @app.get("/api/cards", response_model=list[Card])
    def list_cards():
        with Session(engine) as db:
            return db.scalars(select(Flashcard).order_by(Flashcard.position)).all()

    @app.put("/api/cards/{card_id}/difficulty", response_model=Card)
    def rate_card(card_id: int, update: DifficultyUpdate):
        with Session(engine) as db, db.begin():
            card = db.get(Flashcard, card_id)
            if card is None:
                raise HTTPException(status_code=404, detail="Card not found")
            statement = insert(Rating).values(card_id=card_id, difficulty=update.difficulty)
            db.execute(statement.on_conflict_do_update(
                index_elements=[Rating.card_id],
                set_={"difficulty": statement.excluded.difficulty},
            ))
            db.refresh(card)
            return Card.model_validate(card, from_attributes=True)

    return app


app = create_app()

