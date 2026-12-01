# Cadastro de Pessoas

Aplicação web para cadastrar pessoas e calcular o peso ideal de cada uma. O backend é uma API REST em Django, o frontend é em Angular e os dados ficam em PostgreSQL. Tudo sobe com Docker.

| Camada | Stack |
|---|---|
| Backend | Python 3.12 · Django 5.2 · Django Ninja (REST + Swagger) · Pydantic v2 · SQLAlchemy 2.0 · Alembic |
| Frontend | Angular 20 (standalone, signals, Reactive Forms) · HTML5 · SCSS |
| Banco | PostgreSQL 16 |
| Qualidade | Pytest (78 testes, 99% de cobertura) · Karma/Jasmine (19 testes) · Ruff |
| Infra | Docker Compose · Gunicorn · Nginx (proxy reverso) |

---

## Como rodar

**Pré-requisito:** Docker.

```bash
docker compose up --build
```

| O quê | URL |
|---|---|
| Aplicação | http://localhost:8080 |
| Swagger (OpenAPI) | http://localhost:8080/api/docs |
| Health check | http://localhost:8080/api/health |

O Compose sobe três serviços:

| Serviço | O que faz | Porta na máquina |
|---|---|---|
| `db` | PostgreSQL com volume persistente e healthcheck | 5434 |
| `api` | Espera o banco ficar pronto, aplica as migrations do Alembic e sobe o Gunicorn | (interna, 8000) |
| `web` | Angular compilado e servido pelo Nginx, que também repassa `/api` para a API | 8080 |

Num banco novo, as migrations também cadastram 10 pessoas de exemplo (5 homens e 5 mulheres), definidas em `backend/src/infrastructure/migrations/versions/20261201_c3d4e5f6a7b8_seed_default_persons.py`.

Para parar os serviços:

```bash
docker compose down
```

Para parar e **apagar os dados do banco** (o próximo `up` recria tudo do zero, com as pessoas de exemplo):

```bash
docker compose down -v
```

### Variáveis de ambiente

Não é preciso criar `.env`: todas as variáveis têm valor padrão. Para mudar algum valor (por exemplo, uma porta já ocupada), copie o modelo e edite:

```bash
cp .env.example .env
```

| Variável | Padrão | Uso |
|---|---|---|
| `POSTGRES_DB` / `POSTGRES_USER` / `POSTGRES_PASSWORD` | `persons_db` / `persons_user` / `persons_pass` | Credenciais do banco |
| `POSTGRES_HOST_PORT` | `5434` | Porta do banco na sua máquina |
| `WEB_HOST_PORT` | `8080` | Porta da aplicação na sua máquina |
| `DJANGO_SECRET_KEY` | `change-me-in-production` | Chave do Django (troque em produção) |
| `DJANGO_DEBUG` | `false` | Modo debug |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1,api` | Hosts aceitos pela API |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:4200` | Origens liberadas no CORS, para chamadas à API vindas de outro endereço |

### Modo desenvolvimento (hot reload)

```bash
docker compose -f compose.yaml -f compose.dev.yaml up --build
```

- Front com `ng serve`: http://localhost:4200
- API com `runserver`: http://localhost:8000

O código das pastas `backend/` e `frontend/` fica montado nos containers, então as alterações aparecem sem rebuild.

### Rodando sem Docker (só o banco no Docker)

```bash
docker compose up -d db
```

Backend:

```bash
cd backend
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
alembic upgrade head
python manage.py runserver
```

Frontend:

```bash
cd frontend
npm install
npm start
```

Sem `DATABASE_URL` definida, a API usa por padrão `localhost:5434`, que é a porta do Postgres do Compose.

### Testes

Backend (unitários e de integração, com cobertura):

```bash
docker compose exec api pytest --cov=src
```

Frontend:

```bash
cd frontend && npx ng test --watch=false --browsers=ChromeHeadless
```

Os testes de integração criam e usam um banco separado (`persons_db_test`), então não mexem nos dados da aplicação.

---

## Funcionalidades

A tela tem a lista de pessoas à esquerda e o editor à direita.

- **Incluir:** cadastra a pessoa preenchida no formulário.
- **Pesquisar:** lista as pessoas, com paginação. O campo "Nome ou CPF" busca por parte do nome ou, se tiver só números, por CPF. Os chips **Todos / Masculino / Feminino** filtram por sexo e mostram o total de cada um.
- **Alterar, Excluir e Peso ideal:** ficam habilitados depois de pesquisar e selecionar uma pessoa da lista. Excluir pede confirmação.
- **Peso ideal:** calculado no servidor e mostrado numa popup, com a conta preenchida, o peso atual e quanto ele está acima ou abaixo do ideal. O resultado é arredondado para 2 casas:
  - homens: `(72,7 × altura) − 58`
  - mulheres: `(62,1 × altura) − 44,7`

### Regras de validação

| Campo | Regra |
|---|---|
| Nome | Obrigatório, até 150 caracteres e no mínimo 3 letras (espaços, pontos e números não contam) |
| CPF | Obrigatório e válido (dígitos verificadores). Aceita com ou sem máscara e não pode repetir |
| Data de nascimento | De 01/01/1900 até hoje |
| Sexo | `M` ou `F` |
| Altura | De 0,50 m a 2,20 m |
| Peso | De 2,5 kg a 300 kg |

Os limites incluem os valores da ponta. As regras são checadas no formulário, no DTO e na entidade de domínio. CPF único, sexo, altura, peso e data também têm `UNIQUE`/`CHECK` no banco.

Os campos só ficam vermelhos depois de uma tentativa de salvar, e o aviso some quando o campo é editado. Erros vindos do servidor aparecem no campo correspondente.

---

## API

Prefixo `/api/v1`. A documentação interativa fica em `/api/docs`.

| Método | Rota | Ação | Sucesso |
|---|---|---|---|
| POST | `/persons` | Incluir | 201 |
| GET | `/persons?name=&cpf=&sex=&page=&page_size=` | Pesquisar (paginado) | 200 |
| GET | `/persons/summary` | Totais por sexo | 200 |
| GET | `/persons/{id}` | Detalhar | 200 |
| PUT | `/persons/{id}` | Alterar | 200 |
| DELETE | `/persons/{id}` | Excluir | 204 |
| GET | `/persons/{id}/ideal-weight` | Peso ideal | 200 |

A pesquisa devolve `{items, total, page, page_size, pages}`, com até 100 itens por página.

Todos os erros seguem o formato `{code, message, details}`:

| Status | Quando |
|---|---|
| 404 | Pessoa não encontrada |
| 409 | CPF já cadastrado |
| 422 | Dados inválidos (`details` traz a mensagem de cada campo, em português) |
| 500 | Erro inesperado (registrado em log, sem expor detalhes internos) |

### Tabela `persons`

| Coluna | Tipo |
|---|---|
| `id` | `SERIAL` (chave primária) |
| `name` | `VARCHAR(150)`, com índice |
| `birth_date` | `DATE` |
| `cpf` | `VARCHAR(11)`, único, só dígitos |
| `sex` | `CHAR(1)`, `M` ou `F` |
| `height` | `NUMERIC(4,2)`, em metros |
| `weight` | `NUMERIC(5,2)`, em kg |
| `created_at` / `updated_at` | `TIMESTAMPTZ`, preenchidos pelo banco |

---

## Arquitetura

### Como o front encontra a API

O front **nunca** tem a URL do backend fixa no código. Ele sempre chama o caminho relativo `/api/v1/...` (`frontend/src/environments/environment.ts`), e um **proxy reverso** decide para onde a chamada vai:

| Ambiente | Quem atende `/api` |
|---|---|
| `ng serve` local | `proxy.conf.js` → `http://localhost:8000` |
| `ng serve` no Docker (dev) | `proxy.conf.js` com `API_PROXY_TARGET=http://api:8000` |
| Docker (padrão) | `nginx.conf` → `proxy_pass http://api:8000` |

Com isso, o mesmo build roda em qualquer ambiente e não há problema de CORS, porque front e API ficam na mesma origem.

### Backend: camadas com Clean Architecture

```
                 ┌─────────────────────────────────────────────┐
 HTTP / JSON ──▶ │ presentation  (Django + Ninja)              │  Controllers, handlers de erro
                 └───────────────┬─────────────────────────────┘
                                 ▼
                 ┌─────────────────────────────────────────────┐
                 │ application                                 │  DTOs (Pydantic), Service, Tasks
                 └───────────────┬─────────────────────────────┘
                                 ▼
                 ┌─────────────────────────────────────────────┐
                 │ domain  (Python puro, sem frameworks)       │  Entidade Person, Cpf, Sex,
                 │                                             │  PersonRepository (interface)
                 └───────────────▲─────────────────────────────┘
                                 │ implementa
                 ┌───────────────┴─────────────────────────────┐
                 │ infrastructure                              │  SQLAlchemy, Alembic,
                 │                                             │  Repository, Unit of Work
                 └─────────────────────────────────────────────┘
```

Caminho de uma requisição:

```
Controller (person_controller.py)  recebe o JSON → Pydantic valida → DTO
   └─▶ PersonService (person_service.py)  recebe o DTO
         └─▶ CreatePersonTask / UpdatePersonTask / DeletePersonTask / SearchPersonsTask / ...
               └─▶ UnitOfWork + PersonRepository (interface)
                     └─▶ SqlAlchemyPersonRepository → PostgreSQL
```

- **domain:** regras de negócio. Não importa Django, SQLAlchemy nem Pydantic.
- **application:** um caso de uso por Task. O Service recebe o DTO e chama a Task certa.
- **infrastructure:** implementa o repositório com SQLAlchemy. O schema é versionado com Alembic.
- **presentation:** controllers do Django Ninja, que rodam dentro do Django. `dependencies.py` é o único lugar que liga as implementações reais às abstrações.

| Princípio SOLID | Onde aparece |
|---|---|
| **S**: responsabilidade única | Uma Task por ação. O Controller só traduz HTTP, o Service orquestra, o Mapper converte. |
| **O**: aberto/fechado | Uma ação nova vira uma Task nova, sem mexer nas existentes. |
| **L**: substituição de Liskov | `InMemoryPersonRepository` (testes) substitui o repositório SQLAlchemy sem mudar as Tasks. |
| **I**: segregação de interfaces | `PersonRepository` expõe só o que os casos de uso precisam. |
| **D**: inversão de dependência | As Tasks dependem de `UnitOfWork`/`PersonRepository` (abstrações), não do SQLAlchemy. |

### Frontend: organização por funcionalidade

```
frontend/src/app/
├── core/                 serviços globais: config da API, interceptor de erros, avisos (toasts)
├── shared/               reutilizáveis: modal (<dialog> HTML5), confirmação, pipe/máscara/validador de CPF
└── features/persons/     tudo sobre pessoas
    ├── data-access/      chamadas à API, modelos, formulário e validações
    ├── components/       lista, formulário e popup de peso ideal (só exibem)
    ├── pages/            a tela: estado (signals) e ações
    └── persons.routes.ts carregada sob demanda (lazy loading)
```
