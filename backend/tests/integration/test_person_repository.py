from datetime import date
from decimal import Decimal

import pytest

from src.domain.entities.person import Person
from src.domain.exceptions import DuplicateCpfError
from src.domain.repositories.person_repository import PersonSearchCriteria
from src.domain.value_objects import Sex
from src.infrastructure.database.session import get_session_factory
from src.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from tests.factories import make_cpf

pytestmark = pytest.mark.integration


def new_person(name: str = "Maria Silva", cpf: str = "52998224725") -> Person:
    return Person(name, date(1990, 5, 20), cpf, "F", Decimal("1.65"), Decimal("60.5"))


@pytest.fixture
def uow() -> SqlAlchemyUnitOfWork:
    return SqlAlchemyUnitOfWork(get_session_factory())


def test_add_and_get_roundtrip(uow):
    with uow:
        created = uow.persons.add(new_person())
        uow.commit()

    with uow:
        loaded = uow.persons.get_by_id(created.id)

    assert loaded == created
    assert loaded.weight == Decimal("60.50")


def test_changes_without_commit_are_rolled_back(uow):
    with uow:
        uow.persons.add(new_person())

    with uow:
        assert uow.persons.get_by_cpf("52998224725") is None


def test_unique_cpf_constraint_becomes_domain_error(uow):
    with uow:
        uow.persons.add(new_person())
        uow.commit()

    with uow, pytest.raises(DuplicateCpfError):
        uow.persons.add(new_person(name="Outra"))


def test_search_is_case_insensitive_and_paginated(uow):
    with uow:
        for i, name in enumerate(["ana", "MARIA", "Mariana", "Bruno"]):
            uow.persons.add(new_person(name=name, cpf=make_cpf(f"20000000{i}")))
        uow.commit()

    with uow:
        result = uow.persons.search(PersonSearchCriteria(name="mari", offset=0, limit=1))

    assert result.total == 2
    assert [p.name for p in result.items] == ["MARIA"]


def test_search_by_sex_and_count_by_sex(uow):
    with uow:
        uow.persons.add(new_person(name="Maria", cpf=make_cpf("600000001")))
        male = new_person(name="João", cpf=make_cpf("600000002"))
        male.sex = Sex.MALE
        uow.persons.add(male)
        uow.commit()

    with uow:
        result = uow.persons.search(PersonSearchCriteria(sex=Sex.MALE))
        counts = uow.persons.count_by_sex()

    assert [p.name for p in result.items] == ["João"]
    assert counts == {Sex.MALE: 1, Sex.FEMALE: 1}
