"""Accès base de données (SQLAlchemy 2.0). SQLite en dev, PostgreSQL en production."""

from __future__ import annotations

from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import StaticPool


class Base(DeclarativeBase):
    pass


_fabrique: sessionmaker[Session] | None = None


def initialiser(url: str) -> None:
    """Construit le moteur et la fabrique de sessions ; crée les tables."""
    global _fabrique
    if url.startswith("sqlite"):
        moteur = create_engine(
            url, connect_args={"check_same_thread": False}, poolclass=StaticPool
        )
    else:
        moteur = create_engine(url)
    _fabrique = sessionmaker(bind=moteur, expire_on_commit=False)

    from app import modeles  # noqa: F401 — enregistre les modèles sur Base

    Base.metadata.create_all(moteur)


def obtenir_session() -> Iterator[Session]:
    if _fabrique is None:
        raise RuntimeError("Base de données non initialisée — appeler db.initialiser().")
    session = _fabrique()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
