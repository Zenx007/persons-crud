from collections.abc import Sequence

from alembic import op

revision: str = "b7c1d2e3f4a5"
down_revision: str | None = "4a9eece4ed87"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

NEW_CONSTRAINTS = {
    "ck_persons_height_range": "height BETWEEN 0.50 AND 2.20",
    "ck_persons_weight_range": "weight BETWEEN 2.5 AND 300",
    "ck_persons_birth_date_min": "birth_date >= DATE '1900-01-01'",
}


def upgrade() -> None:
    op.drop_constraint(op.f("ck_persons_height_positive"), "persons", type_="check")
    op.drop_constraint(op.f("ck_persons_weight_positive"), "persons", type_="check")
    for name, condition in NEW_CONSTRAINTS.items():
        op.execute(f"ALTER TABLE persons ADD CONSTRAINT {name} CHECK ({condition}) NOT VALID")


def downgrade() -> None:
    for name in NEW_CONSTRAINTS:
        op.drop_constraint(op.f(name), "persons", type_="check")
    op.create_check_constraint(op.f("ck_persons_height_positive"), "persons", "height > 0")
    op.create_check_constraint(op.f("ck_persons_weight_positive"), "persons", "weight > 0")
