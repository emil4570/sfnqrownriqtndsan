from pydantic import Field, model_validator

from .base import BaseSchema
from app.models.enums import DoctorPosition


class DoctorCreate(BaseSchema):
    full_name: str = Field(min_length=2, max_length=150)
    position: DoctorPosition
    phone: str = Field(min_length=5, max_length=20)


class DoctorUpdate(BaseSchema):
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    position: DoctorPosition | None = None
    phone: str | None = Field(default=None, min_length=5, max_length=20)

    @model_validator(mode="after")
    def validate_required_fields(self):
        for field in ("full_name", "position", "phone"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} не может быть пустым")
        return self


class DoctorRead(BaseSchema):
    id: int
    full_name: str
    position: DoctorPosition
    phone: str


class DoctorFilters(BaseSchema):
    position: DoctorPosition | None = None
    search: str | None = None