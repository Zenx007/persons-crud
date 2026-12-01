from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from src.domain.entities.person import Person
from src.domain.value_objects import Sex


@dataclass(frozen=True, slots=True)
class PersonSearchCriteria:
    name: str | None = None
    cpf: str | None = None
    sex: Sex | None = None
    offset: int = 0
    limit: int = 10


@dataclass(frozen=True, slots=True)
class PersonSearchResult:
    items: list[Person]
    total: int


class PersonRepository(ABC):
    @abstractmethod
    def add(self, person: Person) -> Person: ...

    @abstractmethod
    def update(self, person: Person) -> Person: ...

    @abstractmethod
    def delete(self, person_id: int) -> None: ...

    @abstractmethod
    def get_by_id(self, person_id: int) -> Person | None: ...

    @abstractmethod
    def get_by_cpf(self, cpf: str) -> Person | None: ...

    @abstractmethod
    def search(self, criteria: PersonSearchCriteria) -> PersonSearchResult: ...

    @abstractmethod
    def count_by_sex(self) -> dict[Sex, int]: ...
