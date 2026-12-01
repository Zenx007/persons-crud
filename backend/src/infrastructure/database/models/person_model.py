from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import CHAR, CheckConstraint, Date, DateTime, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.database.base import Base


class PersonModel(Base):
    __tablename__ = "persons"
    __table_args__ = (
        CheckConstraint("sex IN ('M', 'F')", name="sex_valid"),
        CheckConstraint("height BETWEEN 0.50 AND 2.20", name="height_range"),
        CheckConstraint("weight BETWEEN 2.5 AND 300", name="weight_range"),
        CheckConstraint("birth_date >= DATE '1900-01-01'", name="birth_date_min"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), index=True)
    birth_date: Mapped[date] = mapped_column(Date)
    cpf: Mapped[str] = mapped_column(String(11), unique=True)
    sex: Mapped[str] = mapped_column(CHAR(1))
    height: Mapped[Decimal] = mapped_column(Numeric(4, 2))
    weight: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
