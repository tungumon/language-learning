from sqlalchemy import Enum, ForeignKey, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Rating(Base):
    __tablename__ = "ratings"

    card_id: Mapped[int] = mapped_column(ForeignKey("cards.id"), primary_key=True)
    difficulty: Mapped[str] = mapped_column(
        Enum("easy", "difficult", create_constraint=True, validate_strings=True)
    )


class Flashcard(Base):
    __tablename__ = "cards"

    id: Mapped[int] = mapped_column(primary_key=True)
    position: Mapped[int] = mapped_column(unique=True)
    english: Mapped[str] = mapped_column(Text)
    korean: Mapped[str] = mapped_column(Text)
    rating: Mapped[Rating | None] = relationship(lazy="joined")

    @property
    def difficulty(self) -> str | None:
        return self.rating.difficulty if self.rating else None
