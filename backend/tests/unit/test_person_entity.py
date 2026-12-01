from datetime import date, timedelta
from decimal import Decimal

import pytest

from src.domain.entities.person import Person
from src.domain.exceptions import InvalidPersonDataError
from src.domain.value_objects import Sex


def build_person(**overrides) -> Person:
    data = {
        "name": "Maria Silva",
        "birth_date": date(1990, 5, 20),
        "cpf": "52998224725",
        "sex": "F",
        "height": Decimal("1.65"),
        "weight": Decimal("60"),
    }
    data.update(overrides)
    return Person(**data)


@pytest.mark.parametrize(
    ("sex", "height", "expected"),
    [
        ("M", "1.80", Decimal("72.86")),
        ("M", "1.75", Decimal("69.23")),
        ("F", "1.65", Decimal("57.77")),
        ("F", "1.60", Decimal("54.66")),
    ],
)
def test_calculate_ideal_weight(sex, height, expected):
    person = build_person(sex=sex, height=Decimal(height))

    assert person.calculate_ideal_weight() == expected


def test_constructor_follows_exam_signature_and_normalizes_values():
    person = Person("  João  ", date(1985, 1, 10), "529.982.247-25", "M", 1.8, 82.5)

    assert person.name == "João"
    assert str(person.cpf) == "52998224725"
    assert person.sex is Sex.MALE
    assert person.height == Decimal("1.8")


def test_invalid_data_reports_every_field():
    with pytest.raises(InvalidPersonDataError) as exc_info:
        build_person(
            name=" ",
            birth_date=date.today() + timedelta(days=1),
            height=Decimal("0"),
            weight=Decimal("-1"),
        )

    assert set(exc_info.value.details) == {"name", "birth_date", "height", "weight"}


def test_invalid_sex_is_rejected():
    with pytest.raises(ValueError):
        build_person(sex="X")


def test_update_keeps_id_and_validates():
    person = build_person(id=7)

    person.update(
        name="Ana",
        birth_date=date(2000, 1, 1),
        cpf="111.444.777-35",
        sex="F",
        height=Decimal("1.70"),
        weight=Decimal("65"),
    )

    assert person.id == 7
    assert person.name == "Ana"
    assert str(person.cpf) == "11144477735"

    with pytest.raises(InvalidPersonDataError):
        person.update(
            name="Ana",
            birth_date=date(2000, 1, 1),
            cpf="11144477735",
            sex="F",
            height=Decimal("0"),
            weight=Decimal("65"),
        )
    assert person.height == Decimal("1.70")


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("birth_date", date(1899, 12, 31)),
        ("height", Decimal("0.49")),
        ("height", Decimal("2.21")),
        ("weight", Decimal("2.4")),
        ("weight", Decimal("300.01")),
    ],
)
def test_values_outside_allowed_ranges_are_rejected(field, value):
    with pytest.raises(InvalidPersonDataError) as exc_info:
        build_person(**{field: value})

    assert set(exc_info.value.details) == {field}


def test_restore_keeps_stored_values_without_revalidating():
    person = Person.restore(
        id=3,
        name="João",
        birth_date=date(2004, 7, 6),
        cpf="52998224725",
        sex="M",
        height=Decimal("0.10"),
        weight=Decimal("83"),
    )

    assert person.height == Decimal("0.10")
    with pytest.raises(InvalidPersonDataError):
        person.update(
            name="João",
            birth_date=date(2004, 7, 6),
            cpf="52998224725",
            sex="M",
            height=Decimal("0.10"),
            weight=Decimal("83"),
        )


@pytest.mark.parametrize("name", ["Jo", "A B", "J. 12"])
def test_name_with_less_than_three_letters_is_rejected(name):
    with pytest.raises(InvalidPersonDataError) as exc_info:
        build_person(name=name)

    assert exc_info.value.details == {"name": "Nome deve ter no mínimo 3 letras."}


def test_name_with_three_letters_is_accepted():
    assert build_person(name="Ana").name == "Ana"
