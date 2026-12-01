from typing import Any

from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    code: str = Field(examples=["person_not_found"])
    message: str = Field(examples=["Pessoa com id 1 não encontrada."])
    details: Any = Field(default=None)
