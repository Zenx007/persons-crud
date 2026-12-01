from datetime import date
from decimal import Decimal

from src.infrastructure.database.models import PersonModel
from src.infrastructure.mappers.person_mapper import PersonMapper


def test_loads_records_saved_before_the_current_limits():
    model = PersonModel(
        id=3,
        name="João",
        birth_date=date(2004, 7, 6),
        cpf="52998224725",
        sex="M",
        height=Decimal("0.10"),
        weight=Decimal("83.00"),
    )

    person = PersonMapper.to_entity(model)

    assert person.id == 3
    assert person.height == Decimal("0.10")
