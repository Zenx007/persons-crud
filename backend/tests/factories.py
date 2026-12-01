from datetime import date
from typing import Any


def make_cpf(base: str) -> str:
    digits = base
    for size in (9, 10):
        total = sum(int(digits[i]) * (size + 1 - i) for i in range(size))
        digits += str((total * 10) % 11 % 10)
    return digits


def person_payload(**overrides: Any) -> dict[str, Any]:
    data: dict[str, Any] = {
        "name": "Maria Silva",
        "birth_date": date(1990, 5, 20).isoformat(),
        "cpf": "529.982.247-25",
        "sex": "F",
        "height": 1.65,
        "weight": 60.0,
    }
    data.update(overrides)
    return data
