import logging

from django.http import HttpRequest, HttpResponse
from ninja import NinjaAPI
from ninja.errors import HttpError, ValidationError

from src.domain.exceptions import (
    DomainError,
    DuplicateCpfError,
    InvalidCpfError,
    InvalidPersonDataError,
    PersonNotFoundError,
)

logger = logging.getLogger(__name__)

DOMAIN_STATUS: dict[type[DomainError], int] = {
    PersonNotFoundError: 404,
    DuplicateCpfError: 409,
    InvalidCpfError: 422,
    InvalidPersonDataError: 422,
}


_IGNORED_LOC_PARTS = {"body", "query", "path", "payload", "filters"}

_PT_BR_MESSAGES: dict[str, str] = {
    "missing": "Campo obrigatório.",
    "string_too_short": "Campo obrigatório.",
    "string_too_long": "Texto acima do tamanho máximo ({max_length} caracteres).",
    "greater_than": "Deve ser maior que {gt}.",
    "greater_than_equal": "Deve ser maior ou igual a {ge}.",
    "less_than_equal": "Deve ser menor ou igual a {le}.",
    "enum": "Valor inválido. Use 'M' ou 'F'.",
    "date_from_datetime_parsing": "Data inválida.",
    "date_parsing": "Data inválida.",
    "date_type": "Data inválida.",
    "float_parsing": "Informe um número válido.",
    "float_type": "Informe um número válido.",
    "int_parsing": "Informe um número inteiro válido.",
    "json_invalid": "JSON inválido.",
}


def _pt_number(value: object) -> object:
    if isinstance(value, int | float) and not isinstance(value, bool):
        return f"{value:g}".replace(".", ",")
    return value


def _translate(error: dict) -> str:
    template = _PT_BR_MESSAGES.get(error.get("type", ""))
    if template:
        try:
            ctx = {key: _pt_number(value) for key, value in error.get("ctx", {}).items()}
            return template.format(**ctx)
        except (KeyError, IndexError):
            return template
    return str(error.get("msg", "Valor inválido.")).removeprefix("Value error, ")


def _format_validation_errors(errors: list[dict]) -> dict[str, str]:
    formatted: dict[str, str] = {}
    for error in errors:
        loc = [str(p) for p in error.get("loc", []) if p not in _IGNORED_LOC_PARTS]
        formatted[".".join(loc) or "non_field"] = _translate(error)
    return formatted


def register_exception_handlers(api: NinjaAPI) -> None:
    @api.exception_handler(DomainError)
    def handle_domain_error(request: HttpRequest, exc: DomainError) -> HttpResponse:
        status = next((s for cls, s in DOMAIN_STATUS.items() if isinstance(exc, cls)), 400)
        body = {"code": exc.code, "message": exc.message, "details": exc.details}
        return api.create_response(request, body, status=status)

    @api.exception_handler(ValidationError)
    def handle_validation_error(request: HttpRequest, exc: ValidationError) -> HttpResponse:
        return api.create_response(
            request,
            {
                "code": "validation_error",
                "message": "Dados inválidos.",
                "details": _format_validation_errors(exc.errors),
            },
            status=422,
        )

    @api.exception_handler(HttpError)
    def handle_http_error(request: HttpRequest, exc: HttpError) -> HttpResponse:
        return api.create_response(
            request,
            {"code": "http_error", "message": str(exc.message), "details": None},
            status=exc.status_code,
        )

    @api.exception_handler(Exception)
    def handle_unexpected_error(request: HttpRequest, exc: Exception) -> HttpResponse:
        logger.exception("Erro inesperado em %s %s", request.method, request.path)
        return api.create_response(
            request,
            {"code": "internal_error", "message": "Erro interno do servidor.", "details": None},
            status=500,
        )
