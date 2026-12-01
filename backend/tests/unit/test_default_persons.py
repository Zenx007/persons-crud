from decimal import Decimal
from importlib import import_module

from src.domain.entities.person import Person
from src.domain.value_objects import Sex

seed = import_module(
    "src.infrastructure.migrations.versions.20261201_c3d4e5f6a7b8_seed_default_persons"
)


def test_default_persons_are_valid_and_balanced_by_sex():
    people = [
        Person(name, birth_date, cpf, sex, Decimal(height), Decimal(weight))
        for name, birth_date, cpf, sex, height, weight in seed.DEFAULT_PERSONS
    ]

    assert sum(p.sex == Sex.MALE for p in people) == 5
    assert sum(p.sex == Sex.FEMALE for p in people) == 5
    assert len({str(p.cpf) for p in people}) == 10
