from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from src.domain.exceptions import InvalidPersonDataError
from src.domain.value_objects import Cpf, Sex

_TWO_PLACES = Decimal("0.01")

MIN_NAME_LETTERS = 3
MIN_BIRTH_DATE = date(1900, 1, 1)
MIN_HEIGHT = Decimal("0.50")
MAX_HEIGHT = Decimal("2.20")
MIN_WEIGHT = Decimal("2.5")
MAX_WEIGHT = Decimal("300")

_IDEAL_WEIGHT_FACTORS: dict[Sex, tuple[Decimal, Decimal]] = {
    Sex.MALE: (Decimal("72.7"), Decimal("58")),
    Sex.FEMALE: (Decimal("62.1"), Decimal("44.7")),
}


def count_letters(text: str) -> int:
    return sum(char.isalpha() for char in text or "")


@dataclass(slots=True)
class Person:
    name: str
    birth_date: date
    cpf: Cpf
    sex: Sex
    height: Decimal
    weight: Decimal
    id: int | None = field(default=None)

    def __post_init__(self) -> None:
        self.name = (self.name or "").strip()
        self.sex = Sex(self.sex)
        if not isinstance(self.cpf, Cpf):
            self.cpf = Cpf(self.cpf)
        self.height = Decimal(str(self.height))
        self.weight = Decimal(str(self.weight))
        self._validate()

    @classmethod
    def restore(
        cls,
        *,
        id: int,
        name: str,
        birth_date: date,
        cpf: str,
        sex: Sex | str,
        height: Decimal,
        weight: Decimal,
    ) -> Person:
        person = object.__new__(cls)
        person.id = id
        person.name = name
        person.birth_date = birth_date
        person.cpf = Cpf(cpf)
        person.sex = Sex(sex)
        person.height = Decimal(str(height))
        person.weight = Decimal(str(weight))
        return person

    def _validate(self) -> None:
        errors: dict[str, str] = {}
        if not self.name:
            errors["name"] = "Nome é obrigatório."
        elif count_letters(self.name) < MIN_NAME_LETTERS:
            errors["name"] = "Nome deve ter no mínimo 3 letras."
        if self.birth_date > date.today():
            errors["birth_date"] = "Data de nascimento não pode ser futura."
        elif self.birth_date < MIN_BIRTH_DATE:
            errors["birth_date"] = "Data de nascimento deve ser a partir de 01/01/1900."
        if not MIN_HEIGHT <= self.height <= MAX_HEIGHT:
            errors["height"] = "Altura deve estar entre 0,50 m e 2,20 m."
        if not MIN_WEIGHT <= self.weight <= MAX_WEIGHT:
            errors["weight"] = "Peso deve estar entre 2,5 kg e 300 kg."
        if errors:
            raise InvalidPersonDataError("Dados da pessoa inválidos.", errors)

    def calculate_ideal_weight(self) -> Decimal:
        factor, offset = _IDEAL_WEIGHT_FACTORS[self.sex]
        return (factor * self.height - offset).quantize(_TWO_PLACES, ROUND_HALF_UP)

    def update(
        self,
        *,
        name: str,
        birth_date: date,
        cpf: Cpf | str,
        sex: Sex | str,
        height: Decimal,
        weight: Decimal,
    ) -> None:
        updated = Person(name, birth_date, cpf, sex, height, weight, id=self.id)
        self.name, self.birth_date, self.cpf = updated.name, updated.birth_date, updated.cpf
        self.sex, self.height, self.weight = updated.sex, updated.height, updated.weight
