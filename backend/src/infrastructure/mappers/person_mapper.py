from src.domain.entities.person import Person
from src.infrastructure.database.models import PersonModel


class PersonMapper:
    @staticmethod
    def to_entity(model: PersonModel) -> Person:
        return Person.restore(
            id=model.id,
            name=model.name,
            birth_date=model.birth_date,
            cpf=model.cpf,
            sex=model.sex,
            height=model.height,
            weight=model.weight,
        )

    @staticmethod
    def to_model(entity: Person, model: PersonModel | None = None) -> PersonModel:
        model = model or PersonModel()
        model.name = entity.name
        model.birth_date = entity.birth_date
        model.cpf = str(entity.cpf)
        model.sex = entity.sex.value
        model.height = entity.height
        model.weight = entity.weight
        return model
