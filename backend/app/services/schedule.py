from datetime import date, datetime, time, timedelta, timezone

from pydantic import TypeAdapter

from app.schemas.schedule import (
    ScheduleDayRead,
    ScheduleWeekRead,
)
from app.schemas.appointment import AppointmentWithDetails
from app.services.appointment import AppointmentService


class ScheduleService:

    def __init__(self, db):
        self.appointment_service = AppointmentService(db)

    async def get_day(
        self,
        day: date,
        doctor_id: int | None = None,
    ) -> ScheduleDayRead:

        range_start, range_end = _day_bounds(day)

        appointments = await self.appointment_service.get_appointments_in_range(
            range_start,
            range_end,
            doctor_id=doctor_id,
        )

        details = TypeAdapter(list[AppointmentWithDetails]).validate_python(
            appointments
        )

        return ScheduleDayRead(
            date=day,
            appointments=details,
        )

    async def get_week(
        self,
        day: date,
        doctor_id: int | None = None,
    ) -> ScheduleWeekRead:

        week_start = day - timedelta(days=day.weekday())
        week_end = week_start + timedelta(days=6)

        range_start, _ = _day_bounds(week_start)
        _, range_end = _day_bounds(week_end)

        appointments = await self.appointment_service.get_appointments_in_range(
            range_start,
            range_end,
            doctor_id=doctor_id,
        )

        details = TypeAdapter(list[AppointmentWithDetails]).validate_python(
            appointments
        )

        return ScheduleWeekRead(
            week_start=week_start,
            week_end=week_end,
            appointments=details,
        )


def _day_bounds(day: date) -> tuple[datetime, datetime]:

    range_start = datetime.combine(
        day,
        time.min,
        tzinfo=timezone.utc,
    )
    range_end = range_start + timedelta(days=1)

    return range_start, range_end