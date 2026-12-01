import pytest

from tests.factories import make_cpf, person_payload

pytestmark = pytest.mark.integration

BASE_URL = "/api/v1/persons"


def post(client, **overrides):
    return client.post(BASE_URL, person_payload(**overrides), content_type="application/json")


def test_full_crud_flow(client):
    created = post(client)
    assert created.status_code == 201
    person_id = created.json()["id"]

    search = client.get(BASE_URL, {"cpf": "529.982"})
    assert search.status_code == 200
    assert search.json()["total"] == 1

    updated = client.put(
        f"{BASE_URL}/{person_id}",
        person_payload(name="João Souza", sex="M", height=1.80),
        content_type="application/json",
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "João Souza"

    ideal = client.get(f"{BASE_URL}/{person_id}/ideal-weight")
    assert ideal.status_code == 200
    assert ideal.json()["ideal_weight"] == 72.86

    assert client.delete(f"{BASE_URL}/{person_id}").status_code == 204
    assert client.get(f"{BASE_URL}/{person_id}").status_code == 404


def test_duplicate_cpf_returns_409(client):
    post(client)

    response = post(client, name="Outra")

    assert response.status_code == 409
    assert response.json()["code"] == "duplicate_cpf"


def test_validation_errors_return_422_with_field_messages(client):
    response = post(client, name="", cpf="123", sex="X", height=0)

    body = response.json()
    assert response.status_code == 422
    assert body["code"] == "validation_error"
    assert body["details"] == {
        "name": "Campo obrigatório.",
        "cpf": "CPF inválido.",
        "sex": "Valor inválido. Use 'M' ou 'F'.",
        "height": "Deve ser maior ou igual a 0,5.",
    }


def test_not_found_returns_standard_error(client):
    response = client.get(f"{BASE_URL}/999/ideal-weight")

    assert response.status_code == 404
    assert response.json() == {
        "code": "person_not_found",
        "message": "Pessoa com id 999 não encontrada.",
        "details": {"id": 999},
    }


def test_pagination_metadata(client):
    for i in range(12):
        post(client, name=f"Pessoa {i:02d}", cpf=make_cpf(str(300000000 + i)))

    response = client.get(BASE_URL, {"page": 2, "page_size": 5})

    body = response.json()
    assert body["total"] == 12
    assert body["pages"] == 3
    assert body["page"] == 2
    assert [p["name"] for p in body["items"]] == [f"Pessoa {i:02d}" for i in range(5, 10)]


def test_invalid_page_size_is_rejected(client):
    response = client.get(BASE_URL, {"page_size": 1000})

    assert response.status_code == 422


def test_openapi_schema_is_published(client):
    response = client.get("/api/openapi.json")

    paths = response.json()["paths"]
    assert "/api/v1/persons" in paths
    assert "/api/v1/persons/{person_id}/ideal-weight" in paths


def test_summary_and_sex_filter(client):
    post(client, sex="F")
    post(client, name="Carlos", sex="M", cpf=make_cpf("700000001"))

    summary = client.get(f"{BASE_URL}/summary")
    females = client.get(BASE_URL, {"sex": "F"})

    assert summary.status_code == 200
    assert summary.json() == {"total": 2, "male": 1, "female": 1}
    assert females.json()["total"] == 1


def test_out_of_range_values_return_translated_messages(client):
    response = post(client, height=2.5, weight=1, birth_date="1850-01-01")

    assert response.status_code == 422
    details = response.json()["details"]
    assert details["height"] == "Deve ser menor ou igual a 2,2."
    assert details["weight"] == "Deve ser maior ou igual a 2,5."
    assert details["birth_date"] == "Data de nascimento deve ser a partir de 01/01/1900."


def test_short_name_returns_422_with_message(client):
    response = post(client, name="Jo")

    assert response.status_code == 422
    assert response.json()["details"] == {"name": "Nome deve ter no mínimo 3 letras."}
