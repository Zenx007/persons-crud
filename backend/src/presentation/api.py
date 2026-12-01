from ninja import NinjaAPI

from src.presentation.controllers.person_controller import router as person_router
from src.presentation.exception_handlers import register_exception_handlers

api = NinjaAPI(
    title="GTH Persons API",
    version="1.0.0",
    description="CRUD de Pessoa com cálculo de peso ideal (teste técnico Global Tech Holding).",
    docs_url="/docs",
    urls_namespace="api",
)

register_exception_handlers(api)

api.add_router("/v1/persons", person_router)


@api.get("/health", tags=["Health"], summary="Health check")
def health(request):
    return {"status": "ok"}
