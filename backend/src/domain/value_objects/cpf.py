from __future__ import annotations

import re
from dataclasses import dataclass

from src.domain.exceptions import InvalidCpfError


@dataclass(frozen=True, slots=True)
class Cpf:
    value: str

    def __post_init__(self) -> None:
        digits = re.sub(r"\D", "", self.value or "")
        if not self.is_valid(digits):
            raise InvalidCpfError(self.value)
        object.__setattr__(self, "value", digits)

    @staticmethod
    def is_valid(digits: str) -> bool:
        if len(digits) != 11 or digits == digits[0] * 11:
            return False
        for size in (9, 10):
            total = sum(int(digits[i]) * (size + 1 - i) for i in range(size))
            check = (total * 10) % 11 % 10
            if check != int(digits[size]):
                return False
        return True

    @property
    def formatted(self) -> str:
        v = self.value
        return f"{v[:3]}.{v[3:6]}.{v[6:9]}-{v[9:]}"

    def __str__(self) -> str:
        return self.value
