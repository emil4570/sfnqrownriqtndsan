from pydantic import TypeAdapter
from sqlalchemy import or_
from sqlalchemy.exc import SQLAlchemyError

from app.database.dao.doctor_dao import DoctorDao
from app.models.models import Doctor
from app.models.enums import DoctorPosition

from app.schemas.doctor import (
    DoctorCreate,
    DoctorUpdate,
    DoctorRead,
)

from app.schemas.appointment import AppointmentRead

from app.services import BaseService


class DoctorService(BaseService[DoctorDao, DoctorRead]):

    def __init__(self, db):
        super().__init__(
            db,
            DoctorDao(db),
            DoctorRead,
        )

        self.load_list = []

    # Получение всех врачей с поиском и фильтрацией
    async def get_doctors(
        self,
        search: str | None = None,
        position: DoctorPosition | None = None,
    ):

        where_clause = []

        if position is not None:
            where_clause.append(
                Doctor.position == position
            )

        if search and search.strip():
            search_value = f"%{search.strip()}%"

            where_clause.append(
                or_(
                    Doctor.full_name.ilike(search_value),
                    Doctor.phone.ilike(search_value),
                )
            )

        return await self.get_all(
            load=self.load_list,
            where_clause=where_clause,
        )

    # Получение врача по ID
    async def get_doctor(
        self,
        doctor_id: int,
    ) -> DoctorRead | None:

        doctor = await self.dao.get_id(doctor_id)

        if doctor is None:
            return None

        return DoctorRead.model_validate(doctor)

    # Создание врача
    async def create_doctor(
        self,
        data: DoctorCreate,
    ) -> DoctorRead:

        try:
            doctor = await self.dao.create(
                data.model_dump()
            )

            await self.session.commit()
            await self.session.refresh(doctor)

            return DoctorRead.model_validate(doctor)

        except SQLAlchemyError:
            await self.session.rollback()
            raise

    # Обновление врача
    async def update_doctor(
        self,
        doctor_id: int,
        data: DoctorUpdate,
    ) -> DoctorRead | None:

        doctor = await self.dao.get_id(doctor_id)

        if doctor is None:
            return None

        update_data = data.model_dump(
            exclude_unset=True
        )

        if not update_data:
            return DoctorRead.model_validate(doctor)

        try:
            updated_doctor = await self.dao.update(
                data_dict=update_data,
                where_clause=[
                    Doctor.id == doctor_id
                ],
            )

            if updated_doctor is None:
                return None

            await self.session.commit()
            await self.session.refresh(updated_doctor)

            return DoctorRead.model_validate(updated_doctor)

        except SQLAlchemyError:
            await self.session.rollback()
            raise

    # Удаление врача
    async def delete_doctor(
        self,
        doctor_id: int,
    ) -> bool:

        return await self.dao.delete_id(doctor_id)

    # Получение записей врача
    async def get_doctor_appointments(
        self,
        doctor_id: int,
    ) -> list[AppointmentRead] | None:

        doctor = await self.dao.get_id(
            doctor_id,
            load=[Doctor.appointments],
        )

        if doctor is None:
            return None

        appointments = sorted(
            doctor.appointments,
            key=lambda appointment: appointment.start_time,
            reverse=True,
        )

        return TypeAdapter(
            list[AppointmentRead]
        ).validate_python(appointments)