from datetime import datetime

from pydantic import TypeAdapter
from sqlalchemy.exc import SQLAlchemyError

from app.database.dao.appointment_dao import AppointmentDao
from app.database.dao.doctor_dao import DoctorDao
from app.database.dao.patient_dao import PatientDao
from app.database.dao.service_dao import ServiceDao
from app.models.models import Appointment
from app.models.enums import AppointmentStatus
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentUpdate,
    AppointmentStatusUpdate,
    AppointmentRead,
    AppointmentWithDetails,
    AppointmentFilters,
)
from app.services import BaseService


class AppointmentConflictError(Exception):
    pass


class AppointmentBadOperationError(Exception):
    pass


DETAIL_LOAD = [
    Appointment.patient,
    Appointment.doctor,
    Appointment.service,
]

ALLOWED_STATUS_TRANSITIONS: dict[
    AppointmentStatus,
    set[AppointmentStatus],
] = {
    AppointmentStatus.SCHEDULED: {
        AppointmentStatus.COMPLETED,
        AppointmentStatus.CANCELLED,
    },
    AppointmentStatus.COMPLETED: set(),
    AppointmentStatus.CANCELLED: set(),
}


class AppointmentService(BaseService[AppointmentDao, AppointmentRead]):

    def __init__(self, db):
        super().__init__(
            db,
            AppointmentDao(db),
            AppointmentRead,
        )

        self.patient_dao = PatientDao(db)
        self.doctor_dao = DoctorDao(db)
        self.service_dao = ServiceDao(db)

    async def get_appointments(
        self,
        filters: AppointmentFilters,
    ) -> list[AppointmentRead]:

        where_clause = []

        if filters.patient_id is not None:
            where_clause.append(
                Appointment.patient_id == filters.patient_id
            )

        if filters.doctor_id is not None:
            where_clause.append(
                Appointment.doctor_id == filters.doctor_id
            )

        if filters.service_id is not None:
            where_clause.append(
                Appointment.service_id == filters.service_id
            )

        if filters.status is not None:
            where_clause.append(Appointment.status == filters.status)

        if filters.date_from is not None:
            where_clause.append(
                Appointment.start_time >= filters.date_from
            )

        if filters.date_to is not None:
            where_clause.append(
                Appointment.start_time <= filters.date_to
            )

        result = await self.dao.get_list(
            where_clause=where_clause,
            order_field=Appointment.start_time.desc(),
        )

        return TypeAdapter(list[AppointmentRead]).validate_python(result)

    async def get_appointment(
        self,
        appointment_id: int,
    ) -> AppointmentWithDetails | None:

        appointment = await self.dao.get_id(
            appointment_id,
            load=DETAIL_LOAD,
        )

        if appointment is None:
            return None

        return AppointmentWithDetails.model_validate(appointment)

    async def create_appointment(
        self,
        data: AppointmentCreate,
    ) -> AppointmentRead:

        await self._ensure_references_exist(
            data.patient_id,
            data.doctor_id,
            data.service_id,
        )

        overlaps = await self.dao.find_doctor_overlaps(
            data.doctor_id,
            data.start_time,
            data.end_time,
        )

        if overlaps:
            raise AppointmentConflictError(
                "Врач занят в выбранное время"
            )

        create_data = data.model_dump()
        create_data["status"] = AppointmentStatus.SCHEDULED

        try:
            appointment = await self.dao.create(create_data)

            await self.session.commit()
            await self.session.refresh(appointment)

            return AppointmentRead.model_validate(appointment)

        except SQLAlchemyError:
            await self.session.rollback()
            raise

    async def update_appointment(
        self,
        appointment_id: int,
        data: AppointmentUpdate,
    ) -> AppointmentRead | None:

        appointment = await self.dao.get_id(appointment_id)

        if appointment is None:
            return None

        update_data = data.model_dump(exclude_unset=True)

        if not update_data:
            return AppointmentRead.model_validate(appointment)

        if appointment.status == AppointmentStatus.COMPLETED:
            forbidden = {"start_time", "end_time", "doctor_id"}
            if forbidden & update_data.keys():
                raise AppointmentBadOperationError(
                    "Нельзя менять время или врача у проведённого приёма"
                )

        patient_id = update_data.get(
            "patient_id",
            appointment.patient_id,
        )
        doctor_id = update_data.get(
            "doctor_id",
            appointment.doctor_id,
        )
        service_id = update_data.get(
            "service_id",
            appointment.service_id,
        )
        start_time = update_data.get(
            "start_time",
            appointment.start_time,
        )
        end_time = update_data.get(
            "end_time",
            appointment.end_time,
        )

        if (
            patient_id != appointment.patient_id
            or doctor_id != appointment.doctor_id
            or service_id != appointment.service_id
        ):
            await self._ensure_references_exist(
                patient_id,
                doctor_id,
                service_id,
            )

        overlaps = await self.dao.find_doctor_overlaps(
            doctor_id,
            start_time,
            end_time,
            exclude_appointment_id=appointment_id,
        )

        if overlaps:
            raise AppointmentConflictError(
                "Врач занят в выбранное время"
            )

        try:
            updated = await self.dao.update(
                data_dict=update_data,
                where_clause=[Appointment.id == appointment_id],
            )

            if updated is None:
                return None

            await self.session.commit()
            await self.session.refresh(updated)

            return AppointmentRead.model_validate(updated)

        except SQLAlchemyError:
            await self.session.rollback()
            raise

    async def update_status(
        self,
        appointment_id: int,
        data: AppointmentStatusUpdate,
    ) -> AppointmentRead | None:

        appointment = await self.dao.get_id(appointment_id)

        if appointment is None:
            return None

        new_status = data.status

        if new_status == appointment.status:
            return AppointmentRead.model_validate(appointment)

        allowed = ALLOWED_STATUS_TRANSITIONS.get(
            appointment.status,
            set(),
        )

        if new_status not in allowed:
            raise AppointmentBadOperationError(
                f"Нельзя перевести запись из «{appointment.status}» в «{new_status}»"
            )

        try:
            updated = await self.dao.update(
                data_dict={"status": new_status},
                where_clause=[Appointment.id == appointment_id],
            )

            if updated is None:
                return None

            await self.session.commit()
            await self.session.refresh(updated)

            return AppointmentRead.model_validate(updated)

        except SQLAlchemyError:
            await self.session.rollback()
            raise

    async def get_appointments_in_range(
        self,
        range_start: datetime,
        range_end: datetime,
        doctor_id: int | None = None,
    ) -> list[Appointment]:

        where_clause = [
            Appointment.start_time >= range_start,
            Appointment.start_time < range_end,
        ]

        if doctor_id is not None:
            where_clause.append(Appointment.doctor_id == doctor_id)

        result = await self.dao.get_list(
            load=DETAIL_LOAD,
            where_clause=where_clause,
            order_field=Appointment.start_time,
        )

        return result or []

    async def _ensure_references_exist(
        self,
        patient_id: int,
        doctor_id: int,
        service_id: int,
    ) -> None:

        patient = await self.patient_dao.get_id(patient_id)
        doctor = await self.doctor_dao.get_id(doctor_id)
        service = await self.service_dao.get_id(service_id)

        if patient is None:
            raise AppointmentBadOperationError("Пациент не найден")

        if doctor is None:
            raise AppointmentBadOperationError("Врач не найден")

        if service is None:
            raise AppointmentBadOperationError("Услуга не найден")