from datetime import date, datetime, time, timedelta, timezone

from sqlalchemy import func, select

from app.models.models import (
    Patient,
    Doctor,
    Service,
    Appointment,
)
from app.models.enums import AppointmentStatus
from app.schemas.dashboard import DashboardRead


class DashboardService:

    def __init__(self, db):
        self.session = db

    async def get_dashboard(self) -> DashboardRead:

        patients_count = await self._count(Patient)
        doctors_count = await self._count(Doctor)
        services_count = await self._count(Service)

        range_start, range_end = _today_bounds()

        today_base = [
            Appointment.start_time >= range_start,
            Appointment.start_time < range_end,
        ]

        appointments_today_count = await self._count(
            Appointment,
            extra_where=today_base,
        )

        scheduled_today_count = await self._count(
            Appointment,
            extra_where=[
                *today_base,
                Appointment.status == AppointmentStatus.SCHEDULED,
            ],
        )

        completed_today_count = await self._count(
            Appointment,
            extra_where=[
                *today_base,
                Appointment.status == AppointmentStatus.COMPLETED,
            ],
        )

        return DashboardRead(
            patients_count=patients_count,
            doctors_count=doctors_count,
            services_count=services_count,
            appointments_today_count=appointments_today_count,
            scheduled_today_count=scheduled_today_count,
            completed_today_count=completed_today_count,
        )

    async def _count(
        self,
        model,
        extra_where: list | None = None,
    ) -> int:

        statement = select(func.count()).select_from(model)

        if extra_where:
            statement = statement.where(*extra_where)

        result = await self.session.scalar(statement)

        return int(result or 0)


def _today_bounds() -> tuple[datetime, datetime]:

    today = date.today()
    range_start = datetime.combine(
        today,
        time.min,
        tzinfo=timezone.utc,
    )
    range_end = range_start + timedelta(days=1)

    return range_start, range_end