from datetime import datetime

from sqlalchemy import and_, select

from app.database.dao.base_dao import BaseDao
from app.models.models import Appointment
from app.models.enums import AppointmentStatus


class AppointmentDao(BaseDao[Appointment]):
    model = Appointment

    async def find_doctor_overlaps(
        self,
        doctor_id: int,
        start_time: datetime,
        end_time: datetime,
        exclude_appointment_id: int | None = None,
    ) -> list[Appointment]:

        conditions = [
            Appointment.doctor_id == doctor_id,
            Appointment.status != AppointmentStatus.CANCELLED,
            Appointment.start_time < end_time,
            Appointment.end_time > start_time,
        ]

        if exclude_appointment_id is not None:
            conditions.append(Appointment.id != exclude_appointment_id)

        statement = select(Appointment).where(and_(*conditions))
        result = await self.session.scalars(statement)

        return list(result.all())