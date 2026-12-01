from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)

from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connect import get_session

from app.models.enums import AppointmentStatus

from app.services.appointment import (
    AppointmentService,
    AppointmentConflictError,
    AppointmentBadOperationError,
)

from pydantic import AwareDatetime

from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentUpdate,
    AppointmentStatusUpdate,
    AppointmentRead,
    AppointmentWithDetails,
    AppointmentFilters,
)


router = APIRouter(
    prefix="/appointments",
    tags=["Appointments"],
)


DbSession = Annotated[
    AsyncSession,
    Depends(get_session),
]


@router.get(
    "/",
    response_model=list[AppointmentRead],
    status_code=status.HTTP_200_OK,
)
async def get_appointments(
    db: DbSession,
    patient_id: int | None = Query(default=None, gt=0),
    doctor_id: int | None = Query(default=None, gt=0),
    service_id: int | None = Query(default=None, gt=0),
    appointment_status: AppointmentStatus | None = Query(
        default=None,
        alias="status",
    ),
    date_from: AwareDatetime | None = None,
    date_to: AwareDatetime | None = None,
):

    filters = AppointmentFilters(
        patient_id=patient_id,
        doctor_id=doctor_id,
        service_id=service_id,
        status=appointment_status,
        date_from=date_from,
        date_to=date_to,
    )

    appointment_service = AppointmentService(db)

    return await appointment_service.get_appointments(filters)


@router.get(
    "/{appointment_id}",
    response_model=AppointmentWithDetails,
    status_code=status.HTTP_200_OK,
)
async def get_appointment(
    appointment_id: int,
    db: DbSession,
):

    appointment_service = AppointmentService(db)

    appointment = await appointment_service.get_appointment(
        appointment_id
    )

    if appointment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Запись на приём не найдена",
        )

    return appointment


@router.post(
    "/",
    response_model=AppointmentRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_appointment(
    data: AppointmentCreate,
    db: DbSession,
):

    appointment_service = AppointmentService(db)

    try:
        return await appointment_service.create_appointment(data)

    except AppointmentConflictError as err:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(err),
        ) from err

    except AppointmentBadOperationError as err:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(err),
        ) from err


@router.patch(
    "/{appointment_id}",
    response_model=AppointmentRead,
    status_code=status.HTTP_200_OK,
)
async def update_appointment(
    appointment_id: int,
    data: AppointmentUpdate,
    db: DbSession,
):

    if not data.model_fields_set:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Необходимо передать хотя бы одно поле для обновления",
        )

    appointment_service = AppointmentService(db)

    try:
        appointment = await appointment_service.update_appointment(
            appointment_id,
            data,
        )

    except AppointmentConflictError as err:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(err),
        ) from err

    except AppointmentBadOperationError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        ) from err

    if appointment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Запись на приём не найдена",
        )

    return appointment


@router.patch(
    "/{appointment_id}/status",
    response_model=AppointmentRead,
    status_code=status.HTTP_200_OK,
)
async def update_appointment_status(
    appointment_id: int,
    data: AppointmentStatusUpdate,
    db: DbSession,
):

    appointment_service = AppointmentService(db)

    try:
        appointment = await appointment_service.update_status(
            appointment_id,
            data,
        )

    except AppointmentBadOperationError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        ) from err

    if appointment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Запись на приём не найдена",
        )

    return appointment