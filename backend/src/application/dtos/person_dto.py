from __future__ import annotations

import re
from datetime import date
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.application.dtos.pagination import PageParams
from src.domain.entities.person import (
    MAX_HEIGHT,
    MAX_WEIGHT,
    MIN_BIRTH_DATE,
    MIN_HEIGHT,
    MIN_NAME_LETTERS,
    MIN_WEIGHT,
    Person,
    count_letters,
)
from src.domain.value_objects import Cpf, Sex

Name = Annotated[
    str,
    Field(
        min_length=1,
        max_length=150,
        description="Mínimo de 3 letras.",
        examples=["Maria Silva"],
    ),
]
Height = Annotated[
    float,
    Field(
        ge=float(MIN_HEIGHT),
        le=float(MAX_HEIGHT),
        description="Altura em metros, de 0,50 a 2,20.",
        examples=[1.65],
    ),
]
Weight = Annotated[
    float,
    Field(
        ge=float(MIN_WEIGHT),
        le=float(MAX_WEIGHT),
        description="Peso em kg, de 2,5 a 300.",
        examples=[60.5],
    ),
]


def _only_digits(value: str) -> str:
    return re.sub(r"\D", "", value or "")


class PersonInputDTO(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: Name
    birth_date: date = Field(examples=["1990-05-20"], description="A partir de 01/01/1900.")
    cpf: str = Field(examples=["529.982.247-25"], description="Com ou sem máscara.")
    sex: Sex = Field(description="'M' ou 'F'.")
    height: Height
    weight: Weight

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        if count_letters(value) < MIN_NAME_LETTERS:
            raise ValueError("Nome deve ter no mínimo 3 letras.")
        return value

    @field_validator("cpf")
    @classmethod
    def validate_cpf(cls, value: str) -> str:
        digits = _only_digits(value)
        if not Cpf.is_valid(digits):
            raise ValueError("CPF inválido.")
        return digits

    @field_validator("birth_date")
    @classmethod
    def validate_birth_date(cls, value: date) -> date:
        if value > date.today():
            raise ValueError("Data de nascimento não pode ser futura.")
        if value < MIN_BIRTH_DATE:
            raise ValueError("Data de nascimento deve ser a partir de 01/01/1900.")
        return value

    def to_entity(self, person_id: int | None = None) -> Person:
        return Person(
            name=self.name,
            birth_date=self.birth_date,
            cpf=self.cpf,
            sex=self.sex,
            height=self.height,
            weight=self.weight,
            id=person_id,
        )


class PersonCreateDTO(PersonInputDTO):
    pass


class PersonUpdateDTO(PersonInputDTO):
    pass


class PersonResponseDTO(BaseModel):
    id: int
    name: str
    birth_date: date
    cpf: str
    sex: Sex
    height: float
    weight: float

    @classmethod
    def from_entity(cls, person: Person) -> PersonResponseDTO:
        assert person.id is not None
        return cls(
            id=person.id,
            name=person.name,
            birth_date=person.birth_date,
            cpf=str(person.cpf),
            sex=person.sex,
            height=float(person.height),
            weight=float(person.weight),
        )


class PersonFilterDTO(PageParams):
    name: str | None = Field(default=None, description="Busca parcial, sem diferenciar maiúsculas.")
    cpf: str | None = Field(default=None, description="Busca parcial por dígitos.")
    sex: Sex | None = Field(default=None, description="'M' ou 'F'.")

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str | None) -> str | None:
        value = (value or "").strip()
        return value or None

    @field_validator("cpf")
    @classmethod
    def normalize_cpf(cls, value: str | None) -> str | None:
        return _only_digits(value or "") or None


class IdealWeightDTO(BaseModel):
    person_id: int
    name: str
    sex: Sex
    height: float
    weight: float
    ideal_weight: float = Field(description="Peso ideal em kg, com 2 casas decimais.")
    difference: float = Field(description="Peso atual menos o peso ideal, em kg.")


class PersonSummaryDTO(BaseModel):
    total: int
    male: int
    female: int
