from __future__ import annotations

from abc import ABC, abstractmethod

from src.application.interfaces.unit_of_work import UnitOfWork


class Task[InputT, OutputT](ABC):
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    @abstractmethod
    def execute(self, data: InputT) -> OutputT: ...
