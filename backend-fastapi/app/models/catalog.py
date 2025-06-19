from decimal import Decimal

from sqlalchemy import ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class TitleBasic(Base):
    __tablename__ = "title_basics"

    tconst: Mapped[str] = mapped_column(String(20), primary_key=True)
    title_type: Mapped[str | None] = mapped_column(String(50))
    primary_title: Mapped[str | None] = mapped_column(Text)
    original_title: Mapped[str | None] = mapped_column(Text)
    is_adult: Mapped[int | None] = mapped_column(Integer)
    start_year: Mapped[int | None] = mapped_column(Integer)
    end_year: Mapped[int | None] = mapped_column(Integer)
    runtime_minutes: Mapped[int | None] = mapped_column(Integer)
    genres: Mapped[str | None] = mapped_column(Text)


class TitleRating(Base):
    __tablename__ = "title_ratings"

    tconst: Mapped[str] = mapped_column(String(20), ForeignKey("title_basics.tconst"), primary_key=True)
    average_rating: Mapped[Decimal | None] = mapped_column(Numeric(3, 1))
    num_votes: Mapped[int | None] = mapped_column(Integer)


class TitleAka(Base):
    __tablename__ = "title_akas"

    title_id: Mapped[str] = mapped_column(String(20), ForeignKey("title_basics.tconst"), primary_key=True)
    ordering: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str | None] = mapped_column(Text)
    region: Mapped[str | None] = mapped_column(String(10))
    language: Mapped[str | None] = mapped_column(String(10))
    types: Mapped[str | None] = mapped_column(Text)
    attributes: Mapped[str | None] = mapped_column(Text)
    is_original_title: Mapped[int | None] = mapped_column(Integer)


class TitleCrew(Base):
    __tablename__ = "title_crew"

    tconst: Mapped[str] = mapped_column(String(20), ForeignKey("title_basics.tconst"), primary_key=True)
    directors: Mapped[str | None] = mapped_column(Text)
    writers: Mapped[str | None] = mapped_column(Text)


class TitleEpisode(Base):
    __tablename__ = "title_episode"

    tconst: Mapped[str] = mapped_column(String(20), ForeignKey("title_basics.tconst"), primary_key=True)
    parent_tconst: Mapped[str | None] = mapped_column(String(20), ForeignKey("title_basics.tconst"))
    season_number: Mapped[int | None] = mapped_column(Integer)
    episode_number: Mapped[int | None] = mapped_column(Integer)


class TitlePrincipal(Base):
    __tablename__ = "title_principals"

    tconst: Mapped[str] = mapped_column(String(20), ForeignKey("title_basics.tconst"), primary_key=True)
    ordering: Mapped[int] = mapped_column(Integer, primary_key=True)
    nconst: Mapped[str] = mapped_column(String(20), nullable=False)
    category: Mapped[str | None] = mapped_column(String(100))
    job: Mapped[str | None] = mapped_column(Text)
    characters: Mapped[str | None] = mapped_column(Text)


class NameBasic(Base):
    __tablename__ = "name_basics"

    nconst: Mapped[str] = mapped_column(String(20), primary_key=True)
    primary_name: Mapped[str | None] = mapped_column(Text)
    birth_year: Mapped[int | None] = mapped_column(Integer)
    death_year: Mapped[int | None] = mapped_column(Integer)
    primary_profession: Mapped[str | None] = mapped_column(Text)
    known_for_titles: Mapped[str | None] = mapped_column(Text)
