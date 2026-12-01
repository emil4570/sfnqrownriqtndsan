from datetime import date

from pydantic import EmailStr, Field, model_validator

from app.schemas.base import BaseSchema


class PatientCreate(BaseSchema):
    full_name: str = Field(min_length=2, max_length=150)
    birth_date: date
    phone: str = Field(min_length=5, max_length=20)
    email: EmailStr | None = None


class PatientUpdate(BaseSchema):
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    birth_date: date | None = None
    phone: str | None = Field(default=None, min_length=5, max_length=20)
    email: EmailStr | None = None

    @model_validator(mode="after")
    def validate_required_fields(self):
        for field in ("full_name", "birth_date", "phone"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} не может быть пустым")
        return self


class PatientRead(BaseSchema):
    id: int
    full_name: str
    birth_date: date
    phone: str
    email: EmailStr | None


class PatientFilters(BaseSchema):
    search: str | None = None