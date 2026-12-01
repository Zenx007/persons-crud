from collections.abc import Sequence
from datetime import date
from decimal import Decimal

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import insert

revision: str = "c3d4e5f6a7b8"
down_revision: str | None = "b7c1d2e3f4a5"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

persons = sa.table(
    "persons",
    sa.column("name", sa.String),
    sa.column("birth_date", sa.Date),
    sa.column("cpf", sa.String),
    sa.column("sex", sa.CHAR),
    sa.column("height", sa.Numeric),
    sa.column("weight", sa.Numeric),
)

DEFAULT_PERSONS = [
    ("Carlos Eduardo Lima", date(1985, 3, 14), "12345678143", "M", "1.78", "82.40"),
    ("Rafael Souza Martins", date(1992, 7, 2), "23456789254", "M", "1.72", "70.10"),
    ("Bruno Henrique Alves", date(1978, 11, 23), "34567891309", "M", "1.85", "91.00"),
    ("Lucas Ferreira Rocha", date(2001, 1, 9), "45678912445", "M", "1.69", "64.50"),
    ("Marcos Vinícius Costa", date(1966, 5, 30), "56789123563", "M", "1.75", "78.30"),
    ("Ana Beatriz Santos", date(1990, 9, 17), "67891234663", "F", "1.64", "58.20"),
    ("Juliana Carvalho Dias", date(1987, 4, 5), "78912345745", "F", "1.70", "63.00"),
    ("Fernanda Oliveira Pinto", date(1995, 12, 28), "89123456809", "F", "1.58", "52.70"),
    ("Patrícia Gomes Ribeiro", date(1973, 8, 11), "91234567954", "F", "1.67", "68.40"),
    ("Camila Araújo Mendes", date(2003, 6, 21), "13579246828", "F", "1.61", "55.90"),
]


def upgrade() -> None:
    rows = [
        {
            "name": name,
            "birth_date": birth_date,
            "cpf": cpf,
            "sex": sex,
            "height": Decimal(height),
            "weight": Decimal(weight),
        }
        for name, birth_date, cpf, sex, height, weight in DEFAULT_PERSONS
    ]
    op.execute(insert(persons).values(rows).on_conflict_do_nothing(index_elements=["cpf"]))


def downgrade() -> None:
    cpfs = [cpf for _, _, cpf, *_ in DEFAULT_PERSONS]
    op.execute(persons.delete().where(persons.c.cpf.in_(cpfs)))
