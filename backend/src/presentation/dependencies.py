from src.application.interfaces.unit_of_work import UnitOfWork
from src.application.services.person_service import PersonService
from src.infrastructure.database.session import get_session_factory
from src.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork


def get_unit_of_work() -> UnitOfWork:
    return SqlAlchemyUnitOfWork(get_session_factory())


def get_person_service() -> PersonService:
    return PersonService(get_unit_of_work())
