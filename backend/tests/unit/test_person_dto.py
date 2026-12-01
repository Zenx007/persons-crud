from datetime import date, timedelta

import pytest
from pydantic import ValidationError

from src.application.dtos.person_dto import PersonCreateDTO, PersonFilterDTO
from tests.factories import person_payload


def test_cpf_mask_is_removed():
    dto = PersonCreateDTO(**person_payload(cpf="529.982.247-25"))

    assert dto.cpf == "52998224725"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("cpf", "529.982.247-24"),
        ("sex", "X"),
        ("height", 0),
        ("height", 0.49),
        ("height", 2.21),
        ("weight", -5),
        ("weight", 2.4),
        ("weight", 300.01),
        ("birth_date", "1899-12-31"),
        ("name", ""),
        ("name", "Jo"),
        ("name", "A. B."),
        ("birth_date", (date.today() + timedelta(days=1)).isoformat()),
    ],
)
def test_invalid_input_is_rejected(field, value):
    with pytest.raises(ValidationError) as exc_info:
        PersonCreateDTO(**person_payload(**{field: value}))

    assert exc_info.value.errors()[0]["loc"] == (field,)


def test_filter_normalizes_values_and_computes_offset():
    filters = PersonFilterDTO(name="  ", cpf="529.982", page=3, page_size=20)

    assert filters.name is None
    assert filters.cpf == "529982"
    assert filters.offset == 40


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("height", 0.5),
        ("height", 2.2),
        ("weight", 2.5),
        ("weight", 300),
        ("birth_date", "1900-01-01"),
    ],
)
def test_limits_are_inclusive(field, value):
    dto = PersonCreateDTO(**person_payload(**{field: value}))

    assert dto.to_entity() is not None


def test_name_needs_three_letters():
    with pytest.raises(ValidationError) as exc_info:
        PersonCreateDTO(**person_payload(name="J 1"))

    assert "Nome deve ter no mínimo 3 letras." in str(exc_info.value)
    assert PersonCreateDTO(**person_payload(name="Ana")).name == "Ana"
