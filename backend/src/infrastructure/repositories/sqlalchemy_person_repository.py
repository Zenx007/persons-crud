from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.domain.entities.person import Person
from src.domain.exceptions import DuplicateCpfError, PersonNotFoundError
from src.domain.repositories.person_repository import (
    PersonRepository,
    PersonSearchCriteria,
    PersonSearchResult,
)
from src.domain.value_objects import Sex
from src.infrastructure.database.models import PersonModel
from src.infrastructure.mappers.person_mapper import PersonMapper


class SqlAlchemyPersonRepository(PersonRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, person: Person) -> Person:
        model = PersonMapper.to_model(person)
        self._session.add(model)
        self._flush(person)
        return PersonMapper.to_entity(model)

    def update(self, person: Person) -> Person:
        model = self._session.get(PersonModel, person.id)
        if model is None:
            raise PersonNotFoundError(person.id)
        PersonMapper.to_model(person, model)
        self._flush(person)
        return PersonMapper.to_entity(model)

    def _flush(self, person: Person) -> None:
        try:
            self._session.flush()
        except IntegrityError as exc:
            self._session.rollback()
            if "uq_persons_cpf" in str(exc.orig):
                raise DuplicateCpfError(str(person.cpf)) from exc
            raise

    def delete(self, person_id: int) -> None:
        model = self._session.get(PersonModel, person_id)
        if model is not None:
            self._session.delete(model)
            self._session.flush()

    def get_by_id(self, person_id: int) -> Person | None:
        model = self._session.get(PersonModel, person_id)
        return PersonMapper.to_entity(model) if model else None

    def get_by_cpf(self, cpf: str) -> Person | None:
        model = self._session.scalar(select(PersonModel).where(PersonModel.cpf == cpf))
        return PersonMapper.to_entity(model) if model else None

    def search(self, criteria: PersonSearchCriteria) -> PersonSearchResult:
        query = select(PersonModel)
        if criteria.name:
            query = query.where(PersonModel.name.ilike(f"%{criteria.name}%"))
        if criteria.cpf:
            query = query.where(PersonModel.cpf.contains(criteria.cpf))
        if criteria.sex:
            query = query.where(PersonModel.sex == criteria.sex.value)

        total = self._session.scalar(select(func.count()).select_from(query.subquery())) or 0
        models = self._session.scalars(
            query.order_by(PersonModel.name, PersonModel.id)
            .offset(criteria.offset)
            .limit(criteria.limit)
        ).all()
        return PersonSearchResult(items=[PersonMapper.to_entity(m) for m in models], total=total)

    def count_by_sex(self) -> dict[Sex, int]:
        rows = self._session.execute(
            select(PersonModel.sex, func.count()).group_by(PersonModel.sex)
        ).all()
        return {Sex(sex): count for sex, count in rows}
