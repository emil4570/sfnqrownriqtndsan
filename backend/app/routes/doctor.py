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

from app.services.doctor import DoctorService

from app.schemas.doctor import (
    DoctorCreate,
    DoctorUpdate,
    DoctorRead,
)

from app.schemas.appointment import AppointmentRead

from app.models.enums import DoctorPosition


router = APIRouter(
    prefix="/doctors",
    tags=["Doctors"],
)


DbSession = Annotated[
    AsyncSession,
    Depends(get_session),
]


# Получение всех врачей
@router.get(
    "/",
    response_model=list[DoctorRead],
    status_code=status.HTTP_200_OK,
)
async def get_doctors(
    db: DbSession,
    search: str | None = Query(
        default=None,
        max_length=150,
    ),
    position: DoctorPosition | None = None,
):

    doctor_service = DoctorService(db)

    return await doctor_service.get_doctors(
        search=search,
        position=position,
    )


# Получение врача по ID
@router.get(
    "/{doctor_id}",
    response_model=DoctorRead,
    status_code=status.HTTP_200_OK,
)
async def get_doctor(
    doctor_id: int,
    db: DbSession,
):

    doctor_service = DoctorService(db)

    doctor = await doctor_service.get_doctor(
        doctor_id
    )

    if doctor is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Врач не найден",
        )

    return doctor


# Создание врача
@router.post(
    "/",
    response_model=DoctorRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_doctor(
    data: DoctorCreate,
    db: DbSession,
):

    doctor_service = DoctorService(db)

    return await doctor_service.create_doctor(data)


# Обновление врача
@router.patch(
    "/{doctor_id}",
    response_model=DoctorRead,
    status_code=status.HTTP_200_OK,
)
async def update_doctor(
    doctor_id: int,
    data: DoctorUpdate,
    db: DbSession,
):

    if not data.model_fields_set:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Необходимо передать данные для обновления",
        )

    doctor_service = DoctorService(db)

    doctor = await doctor_service.update_doctor(
        doctor_id,
        data,
    )

    if doctor is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Врач не найден",
        )

    return doctor


# Удаление врача
@router.delete(
    "/{doctor_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_doctor(
    doctor_id: int,
    db: DbSession,
):

    doctor_service = DoctorService(db)

    try:
        deleted = await doctor_service.delete_doctor(
            doctor_id
        )

    except IntegrityError as err:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Невозможно удалить врача: у него есть записи на приём",
        ) from err

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Врач не найден",
        )

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )


# Получение записей врача
@router.get(
    "/{doctor_id}/appointments",
    response_model=list[AppointmentRead],
    status_code=status.HTTP_200_OK,
)
async def get_doctor_appointments(
    doctor_id: int,
    db: DbSession,
):

    doctor_service = DoctorService(db)

    appointments = await doctor_service.get_doctor_appointments(
        doctor_id
    )

    if appointments is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Врач не найден",
        )

    return appointments