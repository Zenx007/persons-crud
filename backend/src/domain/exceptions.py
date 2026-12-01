class DomainError(Exception):
    code: str = "domain_error"

    def __init__(self, message: str, details: dict | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}


class InvalidCpfError(DomainError):
    code = "invalid_cpf"

    def __init__(self, cpf: str) -> None:
        super().__init__("CPF inválido.", {"cpf": cpf})


class InvalidPersonDataError(DomainError):
    code = "invalid_person_data"


class PersonNotFoundError(DomainError):
    code = "person_not_found"

    def __init__(self, person_id: int) -> None:
        super().__init__(f"Pessoa com id {person_id} não encontrada.", {"id": person_id})


class DuplicateCpfError(DomainError):
    code = "duplicate_cpf"

    def __init__(self, cpf: str) -> None:
        super().__init__("Já existe uma pessoa cadastrada com este CPF.", {"cpf": cpf})
