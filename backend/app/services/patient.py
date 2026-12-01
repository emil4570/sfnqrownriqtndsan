from pydantic import TypeAdapter
from sqlalchemy import or_
from sqlalchemy.exc import SQLAlchemyError

from app.database.dao.patient_dao import PatientDao
from app.models.models import Patient
from app.schemas.patient import (
    PatientCreate,
    PatientUpdate,
    PatientRead,
)
from app.schemas.appointment import AppointmentRead
from app.services import BaseService


class PatientService(BaseService[PatientDao, PatientRead]):

    def __init__(self, db):
        super().__init__(
            db,
            PatientDao(db),
            PatientRead,
        )

        self.load_list = []

    # Получение всех пациентов
    async def get_patients(self, search: str | None = None):

        where_clause = []

        if search and search.strip():
            search_value = f"%{search.strip()}%"

            where_clause.append(
                or_(
                    Patient.full_name.ilike(search_value),
                    Patient.phone.ilike(search_value),
                )
            )

        return await self.get_all(
            load=self.load_list,
            where_clause=where_clause,
        )

    # Получение пациента по ID
    async def get_patient(self, patient_id: int) -> PatientRead | None:

        patient = await self.dao.get_id(patient_id)

        if patient is None:
            return None

        return PatientRead.model_validate(patient)

    # Создание пациента
    async def create_patient(self, data: PatientCreate) -> PatientRead:

        try:
            patient = await self.dao.create(
                data.model_dump()
            )

            await self.session.commit()
            await self.session.refresh(patient)

            return PatientRead.model_validate(patient)

        except SQLAlchemyError:
            await self.session.rollback()
            raise

    # Обновление пациента
    async def update_patient(
        self,
        patient_id: int,
        data: PatientUpdate,
    ) -> PatientRead | None:

        patient = await self.dao.get_id(patient_id)

        if patient is None:
            return None

        update_data = data.model_dump(exclude_unset=True)

        if not update_data:
            return PatientRead.model_validate(patient)

        try:
            updated_patient = await self.dao.update(
                data_dict=update_data,
                where_clause=[
                    Patient.id == patient_id
                ],
            )

            if updated_patient is None:
                return None

            await self.session.commit()
            await self.session.refresh(updated_patient)

            return PatientRead.model_validate(updated_patient)

        except SQLAlchemyError:
            await self.session.rollback()
            raise

    # Удаление пациента
    async def delete_patient(self, patient_id: int) -> bool:

        return await self.dao.delete_id(patient_id)

    # Получение истории посещений пациента
    async def get_patient_appointments(
        self,
        patient_id: int,
    ) -> list[AppointmentRead] | None:

        patient = await self.dao.get_id(
            patient_id,
            load=[Patient.appointments],
        )

        if patient is None:
            return None

        appointments = sorted(
            patient.appointments,
            key=lambda appointment: appointment.start_time,
            reverse=True,
        )

        return TypeAdapter(
            list[AppointmentRead]
        ).validate_python(appointments)