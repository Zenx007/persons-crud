from __future__ import annotations

from abc import ABC, abstractmethod
from types import TracebackType

from src.domain.repositories.person_repository import PersonRepository


class UnitOfWork(ABC):
    persons: PersonRepository

    def __enter__(self) -> UnitOfWork:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.rollback()

    @abstractmethod
    def commit(self) -> None: ...

    @abstractmethod
    def rollback(self) -> None: ...
