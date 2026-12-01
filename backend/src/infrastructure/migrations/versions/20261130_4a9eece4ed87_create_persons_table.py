from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = "4a9eece4ed87"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "persons",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=150), nullable=False),
        sa.Column("birth_date", sa.Date(), nullable=False),
        sa.Column("cpf", sa.String(length=11), nullable=False),
        sa.Column("sex", sa.CHAR(length=1), nullable=False),
        sa.Column("height", sa.Numeric(precision=4, scale=2), nullable=False),
        sa.Column("weight", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("sex IN ('M', 'F')", name=op.f("ck_persons_sex_valid")),
        sa.CheckConstraint("height > 0", name=op.f("ck_persons_height_positive")),
        sa.CheckConstraint("weight > 0", name=op.f("ck_persons_weight_positive")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_persons")),
        sa.UniqueConstraint("cpf", name=op.f("uq_persons_cpf")),
    )
    op.create_index(op.f("ix_persons_name"), "persons", ["name"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_persons_name"), table_name="persons")
    op.drop_table("persons")
