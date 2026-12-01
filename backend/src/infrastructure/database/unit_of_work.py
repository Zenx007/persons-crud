from __future__ import annotations

from sqlalchemy.orm import Session, sessionmaker

from src.application.interfaces.unit_of_work import UnitOfWork
from src.infrastructure.repositories.sqlalchemy_person_repository import (
    SqlAlchemyPersonRepository,
)


class SqlAlchemyUnitOfWork(UnitOfWork):
    def __init__(self, session_factory: sessionmaker) -> None:
        self._session_factory = session_factory
        self._session: Session | None = None

    def __enter__(self) -> SqlAlchemyUnitOfWork:
        self._session = self._session_factory()
        self.persons = SqlAlchemyPersonRepository(self._session)
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        super().__exit__(exc_type, exc, tb)
        assert self._session is not None
        self._session.close()
        self._session = None

    def commit(self) -> None:
        assert self._session is not None
        self._session.commit()

    def rollback(self) -> None:
        if self._session is not None:
            self._session.rollback()
