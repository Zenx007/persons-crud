from datetime import date
from decimal import Decimal

import pytest

from src.application.dtos.person_dto import PersonCreateDTO, PersonFilterDTO, PersonUpdateDTO
from src.application.services.person_service import PersonService
from src.domain.entities.person import Person
from src.domain.exceptions import DuplicateCpfError, PersonNotFoundError
from tests.factories import make_cpf, person_payload
from tests.fakes import FakeUnitOfWork


@pytest.fixture
def uow() -> FakeUnitOfWork:
    return FakeUnitOfWork()


@pytest.fixture
def service(uow) -> PersonService:
    return PersonService(uow)


def create(service: PersonService, **overrides):
    return service.create(PersonCreateDTO(**person_payload(**overrides)))


def test_create_persists_and_commits(service, uow):
    created = create(service)

    assert created.id == 1
    assert created.cpf == "52998224725"
    assert uow.committed is True


def test_create_with_duplicate_cpf_raises(service):
    create(service)

    with pytest.raises(DuplicateCpfError):
        create(service, name="Outra Pessoa")


def test_update_changes_data(service):
    created = create(service)

    updated = service.update(
        created.id, PersonUpdateDTO(**person_payload(name="Maria Souza", weight=58))
    )

    assert updated.name == "Maria Souza"
    assert updated.weight == 58
    assert service.get(created.id).name == "Maria Souza"


def test_update_to_cpf_of_another_person_raises(service):
    first = create(service)
    create(service, cpf=make_cpf("111444777"))

    with pytest.raises(DuplicateCpfError):
        service.update(first.id, PersonUpdateDTO(**person_payload(cpf=make_cpf("111444777"))))


def test_update_missing_person_raises(service):
    with pytest.raises(PersonNotFoundError):
        service.update(99, PersonUpdateDTO(**person_payload()))


def test_delete_removes_person(service):
    created = create(service)

    service.delete(created.id)

    with pytest.raises(PersonNotFoundError):
        service.get(created.id)


def test_delete_missing_person_raises(service):
    with pytest.raises(PersonNotFoundError):
        service.delete(99)


def test_search_filters_and_paginates(service):
    for i, name in enumerate(["Ana", "Bruno", "Mariana", "Marcos", "Maria"]):
        create(service, name=name, cpf=make_cpf(f"10000000{i}"))

    page = service.search(PersonFilterDTO(name="mar", page=1, page_size=2))

    assert page.total == 3
    assert page.pages == 2
    assert [p.name for p in page.items] == ["Marcos", "Maria"]

    second = service.search(PersonFilterDTO(name="mar", page=2, page_size=2))
    assert [p.name for p in second.items] == ["Mariana"]


@pytest.mark.parametrize(("sex", "height", "expected"), [("M", 1.80, 72.86), ("F", 1.65, 57.77)])
def test_calculate_ideal_weight(service, sex, height, expected):
    created = create(service, sex=sex, height=height)

    result = service.calculate_ideal_weight(created.id)

    assert result.ideal_weight == expected
    assert result.person_id == created.id


def test_ideal_weight_reports_current_weight_and_difference(service):
    created = create(service, sex="M", height=1.70, weight=83)

    result = service.calculate_ideal_weight(created.id)

    assert result.ideal_weight == 65.59
    assert result.difference == 17.41
    assert result.weight == 83


def test_search_filters_by_sex(service):
    create(service, name="Ana", sex="F", cpf=make_cpf("400000001"))
    create(service, name="Bruno", sex="M", cpf=make_cpf("400000002"))

    page = service.search(PersonFilterDTO(sex="F"))

    assert [p.name for p in page.items] == ["Ana"]


def test_summarize_counts_by_sex(service):
    create(service, name="Ana", sex="F", cpf=make_cpf("500000001"))
    create(service, name="Bruno", sex="M", cpf=make_cpf("500000002"))
    create(service, name="Caio", sex="M", cpf=make_cpf("500000003"))

    summary = service.summarize()

    assert (summary.total, summary.male, summary.female) == (3, 2, 1)


def test_update_fixes_a_record_saved_before_the_current_limits(service, uow):
    legacy = Person.restore(
        id=1,
        name="João",
        birth_date=date(2004, 7, 6),
        cpf="52998224725",
        sex="M",
        height=Decimal("0.10"),
        weight=Decimal("83"),
    )
    uow.persons._rows[1] = legacy
    uow.persons._next_id = 2

    updated = service.update(
        1, PersonUpdateDTO(**person_payload(name="João", sex="M", height=1.74))
    )

    assert updated.height == 1.74
    assert service.get(1).height == 1.74
