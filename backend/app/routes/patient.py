from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Response,
    status,
)

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.database.connect import get_session

from app.services.patient import PatientService

from app.schemas.patient import (
    PatientCreate,
    PatientUpdate,
    PatientRead,
)

from app.schemas.appointment import AppointmentRead


router = APIRouter(
    prefix="/patients",
    tags=["Patients"],
)


DbSession = Annotated[
    AsyncSession,
    Depends(get_session),
]


# Получение всех пациентов
@router.get(
    "/",
    response_model=list[PatientRead],
    status_code=status.HTTP_200_OK,
)
async def get_patients(
    db: DbSession,
    search: str | None = Query(default=None, max_length=150),
):

    patient_service = PatientService(db)

    return await patient_service.get_patients(search)


# Получение пациента по ID
@router.get(
    "/{patient_id}",
    response_model=PatientRead,
    status_code=status.HTTP_200_OK,
)
async def get_patient(
    patient_id: int,
    db: DbSession,
):

    patient_service = PatientService(db)

    patient = await patient_service.get_patient(patient_id)

    if patient is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пациент не найден",
        )

    return patient


# Создание пациента
@router.post(
    "/",
    response_model=PatientRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_patient(
    data: PatientCreate,
    db: DbSession,
):

    patient_service = PatientService(db)

    return await patient_service.create_patient(data)


# Обновление пациента
@router.patch(
    "/{patient_id}",
    response_model=PatientRead,
    status_code=status.HTTP_200_OK,
)
async def update_patient(
    patient_id: int,
    data: PatientUpdate,
    db: DbSession,
):

    if not data.model_fields_set:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Необходимо передать хотя бы одно поле для обновления",
        )

    patient_service = PatientService(db)

    patient = await patient_service.update_patient(
        patient_id,
        data,
    )

    if patient is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пациент не найден",
        )

    return patient


# Удаление пациента
@router.delete(
    "/{patient_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_patient(
    patient_id: int,
    db: DbSession,
):

    patient_service = PatientService(db)

    try:
        deleted = await patient_service.delete_patient(patient_id)

    except IntegrityError as err:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Невозможно удалить пациента: у него есть записи на приём",
        ) from err

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пациент не найден",
        )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )


# Получение истории посещений пациента
@router.get(
    "/{patient_id}/appointments",
    response_model=list[AppointmentRead],
    status_code=status.HTTP_200_OK,
)
async def get_patient_appointments(
    patient_id: int,
    db: DbSession,
):

    patient_service = PatientService(db)

    appointments = await patient_service.get_patient_appointments(
        patient_id
    )

    if appointments is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пациент не найден",
        )

    return appointments