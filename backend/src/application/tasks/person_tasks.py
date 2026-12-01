from __future__ import annotations

from dataclasses import dataclass

from src.application.dtos.pagination import Page
from src.application.dtos.person_dto import (
    IdealWeightDTO,
    PersonCreateDTO,
    PersonFilterDTO,
    PersonResponseDTO,
    PersonSummaryDTO,
    PersonUpdateDTO,
)
from src.application.tasks.base import Task
from src.domain.entities.person import Person
from src.domain.exceptions import DuplicateCpfError, PersonNotFoundError
from src.domain.repositories.person_repository import PersonSearchCriteria
from src.domain.value_objects import Sex


@dataclass(frozen=True, slots=True)
class UpdatePersonInput:
    person_id: int
    data: PersonUpdateDTO


def _get_or_raise(uow, person_id: int) -> Person:
    person = uow.persons.get_by_id(person_id)
    if person is None:
        raise PersonNotFoundError(person_id)
    return person


class CreatePersonTask(Task[PersonCreateDTO, PersonResponseDTO]):
    def execute(self, data: PersonCreateDTO) -> PersonResponseDTO:
        person = data.to_entity()
        with self._uow as uow:
            if uow.persons.get_by_cpf(str(person.cpf)) is not None:
                raise DuplicateCpfError(str(person.cpf))
            created = uow.persons.add(person)
            uow.commit()
            return PersonResponseDTO.from_entity(created)


class UpdatePersonTask(Task[UpdatePersonInput, PersonResponseDTO]):
    def execute(self, data: UpdatePersonInput) -> PersonResponseDTO:
        with self._uow as uow:
            person = _get_or_raise(uow, data.person_id)
            other = uow.persons.get_by_cpf(data.data.cpf)
            if other is not None and other.id != person.id:
                raise DuplicateCpfError(data.data.cpf)
            person.update(**data.data.model_dump())
            updated = uow.persons.update(person)
            uow.commit()
            return PersonResponseDTO.from_entity(updated)


class DeletePersonTask(Task[int, None]):
    def execute(self, data: int) -> None:
        with self._uow as uow:
            _get_or_raise(uow, data)
            uow.persons.delete(data)
            uow.commit()


class GetPersonTask(Task[int, PersonResponseDTO]):
    def execute(self, data: int) -> PersonResponseDTO:
        with self._uow as uow:
            return PersonResponseDTO.from_entity(_get_or_raise(uow, data))


class SearchPersonsTask(Task[PersonFilterDTO, Page[PersonResponseDTO]]):
    def execute(self, data: PersonFilterDTO) -> Page[PersonResponseDTO]:
        criteria = PersonSearchCriteria(
            name=data.name,
            cpf=data.cpf,
            sex=data.sex,
            offset=data.offset,
            limit=data.page_size,
        )
        with self._uow as uow:
            result = uow.persons.search(criteria)
            items = [PersonResponseDTO.from_entity(p) for p in result.items]
            return Page[PersonResponseDTO].create(items, result.total, data)


class CalculateIdealWeightTask(Task[int, IdealWeightDTO]):
    def execute(self, data: int) -> IdealWeightDTO:
        with self._uow as uow:
            person = _get_or_raise(uow, data)
            ideal_weight = person.calculate_ideal_weight()
            return IdealWeightDTO(
                person_id=data,
                name=person.name,
                sex=person.sex,
                height=float(person.height),
                weight=float(person.weight),
                ideal_weight=float(ideal_weight),
                difference=float(person.weight - ideal_weight),
            )


class SummarizePersonsTask(Task[None, PersonSummaryDTO]):
    def execute(self, data: None = None) -> PersonSummaryDTO:
        with self._uow as uow:
            counts = uow.persons.count_by_sex()
            male, female = counts.get(Sex.MALE, 0), counts.get(Sex.FEMALE, 0)
            return PersonSummaryDTO(total=male + female, male=male, female=female)
