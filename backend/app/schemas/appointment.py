from datetime import datetime

from pydantic import (
    Field,
    AwareDatetime,
    model_validator,
)

from .base import BaseSchema
from .patient import PatientRead
from .doctor import DoctorRead
from .service import ServiceRead

from app.models.enums import AppointmentStatus


class AppointmentCreate(BaseSchema):
    patient_id: int = Field(gt=0)
    doctor_id: int = Field(gt=0)
    service_id: int = Field(gt=0)

    start_time: AwareDatetime
    end_time: AwareDatetime

    complaints: str | None = None
    diagnosis: str | None = None
    recommendations: str | None = None

    @model_validator(mode="after")
    def validate_time(self):
        if self.end_time <= self.start_time:
            raise ValueError(
                "Время окончания должно быть позже времени начала"
            )
        return self


class AppointmentUpdate(BaseSchema):
    patient_id: int | None = Field(default=None, gt=0)
    doctor_id: int | None = Field(default=None, gt=0)
    service_id: int | None = Field(default=None, gt=0)

    start_time: AwareDatetime | None = None
    end_time: AwareDatetime | None = None

    complaints: str | None = None
    diagnosis: str | None = None
    recommendations: str | None = None

    @model_validator(mode="after")
    def validate_fields(self):
        required_fields = (
            "patient_id",
            "doctor_id",
            "service_id",
            "start_time",
            "end_time",
        )

        for field in required_fields:
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} не может быть пустым")

        if self.start_time is not None and self.end_time is not None:
            if self.end_time <= self.start_time:
                raise ValueError(
                    "Время окончания должно быть позже времени начала"
                )

        return self


class AppointmentStatusUpdate(BaseSchema):
    status: AppointmentStatus


class AppointmentRead(BaseSchema):
    id: int

    patient_id: int
    doctor_id: int
    service_id: int

    start_time: datetime
    end_time: datetime

    status: AppointmentStatus

    complaints: str | None
    diagnosis: str | None
    recommendations: str | None


class AppointmentWithDetails(AppointmentRead):
    patient: PatientRead
    doctor: DoctorRead
    service: ServiceRead


class AppointmentFilters(BaseSchema):
    patient_id: int | None = Field(default=None, gt=0)
    doctor_id: int | None = Field(default=None, gt=0)
    service_id: int | None = Field(default=None, gt=0)

    status: AppointmentStatus | None = None

    date_from: AwareDatetime | None = None
    date_to: AwareDatetime | None = None

    @model_validator(mode="after")
    def validate_dates(self):
        if (
            self.date_from is not None
            and self.date_to is not None
            and self.date_from > self.date_to
        ):
            raise ValueError(
                "Начало периода не может быть позже его окончания"
            )

        return self