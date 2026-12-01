from django.http import HttpRequest
from ninja import Query, Router

from src.application.dtos.pagination import Page
from src.application.dtos.person_dto import (
    IdealWeightDTO,
    PersonCreateDTO,
    PersonFilterDTO,
    PersonResponseDTO,
    PersonSummaryDTO,
    PersonUpdateDTO,
)
from src.presentation.dependencies import get_person_service
from src.presentation.schemas import ErrorResponse

router = Router(tags=["Persons"])

NOT_FOUND = {404: ErrorResponse}
VALIDATION = {422: ErrorResponse}


@router.post(
    "",
    response={201: PersonResponseDTO, 409: ErrorResponse, **VALIDATION},
    summary="Incluir pessoa",
)
def create_person(request: HttpRequest, payload: PersonCreateDTO):
    return 201, get_person_service().create(payload)


@router.get("", response=Page[PersonResponseDTO], summary="Pesquisar pessoas (paginado)")
def search_persons(request: HttpRequest, filters: Query[PersonFilterDTO]):
    return get_person_service().search(filters)


@router.get("/summary", response=PersonSummaryDTO, summary="Totais de pessoas por sexo")
def summarize_persons(request: HttpRequest):
    return get_person_service().summarize()


@router.get(
    "/{person_id}",
    response={200: PersonResponseDTO, **NOT_FOUND},
    summary="Detalhar pessoa",
)
def get_person(request: HttpRequest, person_id: int):
    return get_person_service().get(person_id)


@router.put(
    "/{person_id}",
    response={200: PersonResponseDTO, 409: ErrorResponse, **NOT_FOUND, **VALIDATION},
    summary="Alterar pessoa",
)
def update_person(request: HttpRequest, person_id: int, payload: PersonUpdateDTO):
    return get_person_service().update(person_id, payload)


@router.delete("/{person_id}", response={204: None, **NOT_FOUND}, summary="Excluir pessoa")
def delete_person(request: HttpRequest, person_id: int):
    get_person_service().delete(person_id)
    return 204, None


@router.get(
    "/{person_id}/ideal-weight",
    response={200: IdealWeightDTO, **NOT_FOUND},
    summary="Calcular peso ideal",
    description="Homens: (72,7 × altura) − 58 · Mulheres: (62,1 × altura) − 44,7",
)
def calculate_ideal_weight(request: HttpRequest, person_id: int):
    return get_person_service().calculate_ideal_weight(person_id)
