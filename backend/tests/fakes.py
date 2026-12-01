from __future__ import annotations

import copy

from src.application.interfaces.unit_of_work import UnitOfWork
from src.domain.entities.person import Person
from src.domain.repositories.person_repository import (
    PersonRepository,
    PersonSearchCriteria,
    PersonSearchResult,
)
from src.domain.value_objects import Sex


class InMemoryPersonRepository(PersonRepository):
    def __init__(self) -> None:
        self._rows: dict[int, Person] = {}
        self._next_id = 1

    def add(self, person: Person) -> Person:
        stored = copy.deepcopy(person)
        stored.id = self._next_id
        self._rows[stored.id] = stored
        self._next_id += 1
        return copy.deepcopy(stored)

    def update(self, person: Person) -> Person:
        self._rows[person.id] = copy.deepcopy(person)
        return copy.deepcopy(person)

    def delete(self, person_id: int) -> None:
        self._rows.pop(person_id, None)

    def get_by_id(self, person_id: int) -> Person | None:
        person = self._rows.get(person_id)
        return copy.deepcopy(person) if person else None

    def get_by_cpf(self, cpf: str) -> Person | None:
        return next((copy.deepcopy(p) for p in self._rows.values() if str(p.cpf) == cpf), None)

    def search(self, criteria: PersonSearchCriteria) -> PersonSearchResult:
        rows = sorted(self._rows.values(), key=lambda p: (p.name, p.id))
        if criteria.name:
            rows = [p for p in rows if criteria.name.lower() in p.name.lower()]
        if criteria.cpf:
            rows = [p for p in rows if criteria.cpf in str(p.cpf)]
        if criteria.sex:
            rows = [p for p in rows if p.sex == criteria.sex]
        page = rows[criteria.offset : criteria.offset + criteria.limit]
        return PersonSearchResult(items=[copy.deepcopy(p) for p in page], total=len(rows))

    def count_by_sex(self) -> dict[Sex, int]:
        counts: dict[Sex, int] = {}
        for person in self._rows.values():
            counts[person.sex] = counts.get(person.sex, 0) + 1
        return counts


class FakeUnitOfWork(UnitOfWork):
    def __init__(self) -> None:
        self.persons = InMemoryPersonRepository()
        self.committed = False

    def commit(self) -> None:
        self.committed = True

    def rollback(self) -> None:
        pass
