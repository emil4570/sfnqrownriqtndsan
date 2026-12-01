from decimal import Decimal

from pydantic import Field, model_validator

from .base import BaseSchema


class ServiceCreate(BaseSchema):
    name: str = Field(min_length=2, max_length=150)
    description: str | None = None
    price: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2,
    )


class ServiceUpdate(BaseSchema):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = None
    price: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=10,
        decimal_places=2,
    )

    @model_validator(mode="after")
    def validate_required_fields(self):
        for field in ("name", "price"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} не может быть пустым")
        return self


class ServiceRead(BaseSchema):
    id: int
    name: str
    description: str | None
    price: Decimal


class ServiceFilters(BaseSchema):
    search: str | None = None