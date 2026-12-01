from __future__ import annotations

from src.application.dtos.pagination import Page
from src.application.dtos.person_dto import (
    IdealWeightDTO,
    PersonCreateDTO,
    PersonFilterDTO,
    PersonResponseDTO,
    PersonSummaryDTO,
    PersonUpdateDTO,
)
from src.application.interfaces.unit_of_work import UnitOfWork
from src.application.tasks import (
    CalculateIdealWeightTask,
    CreatePersonTask,
    DeletePersonTask,
    GetPersonTask,
    SearchPersonsTask,
    SummarizePersonsTask,
    UpdatePersonInput,
    UpdatePersonTask,
)


class PersonService:
    def __init__(self, uow: UnitOfWork) -> None:
        self._create = CreatePersonTask(uow)
        self._update = UpdatePersonTask(uow)
        self._delete = DeletePersonTask(uow)
        self._get = GetPersonTask(uow)
        self._search = SearchPersonsTask(uow)
        self._ideal_weight = CalculateIdealWeightTask(uow)
        self._summary = SummarizePersonsTask(uow)

    def create(self, dto: PersonCreateDTO) -> PersonResponseDTO:
        return self._create.execute(dto)

    def update(self, person_id: int, dto: PersonUpdateDTO) -> PersonResponseDTO:
        return self._update.execute(UpdatePersonInput(person_id=person_id, data=dto))

    def delete(self, person_id: int) -> None:
        self._delete.execute(person_id)

    def get(self, person_id: int) -> PersonResponseDTO:
        return self._get.execute(person_id)

    def search(self, filters: PersonFilterDTO) -> Page[PersonResponseDTO]:
        return self._search.execute(filters)

    def calculate_ideal_weight(self, person_id: int) -> IdealWeightDTO:
        return self._ideal_weight.execute(person_id)

    def summarize(self) -> PersonSummaryDTO:
        return self._summary.execute(None)
