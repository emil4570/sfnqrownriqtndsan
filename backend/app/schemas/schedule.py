from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from .appointment import AppointmentWithDetails


class ScheduleParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: date
    doctor_id: int | None = Field(default=None, gt=0)


class ScheduleDayRead(BaseModel):
    date: date
    appointments: list[AppointmentWithDetails]


class ScheduleWeekRead(BaseModel):
    week_start: date
    week_end: date
    appointments: list[AppointmentWithDetails]