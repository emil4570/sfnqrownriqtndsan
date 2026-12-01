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

from app.services.service import ServiceService

from app.schemas.service import (
    ServiceCreate,
    ServiceUpdate,
    ServiceRead,
)


router = APIRouter(
    prefix="/services",
    tags=["Services"],
)


DbSession = Annotated[
    AsyncSession,
    Depends(get_session),
]


@router.get(
    "/",
    response_model=list[ServiceRead],
    status_code=status.HTTP_200_OK,
)
async def get_services(
    db: DbSession,
    search: str | None = Query(default=None, max_length=150),
):

    service_service = ServiceService(db)

    return await service_service.get_services(search)


@router.get(
    "/{service_id}",
    response_model=ServiceRead,
    status_code=status.HTTP_200_OK,
)
async def get_service(
    service_id: int,
    db: DbSession,
):

    service_service = ServiceService(db)

    service = await service_service.get_service(service_id)

    if service is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Услуга не найдена",
        )

    return service


@router.post(
    "/",
    response_model=ServiceRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_service(
    data: ServiceCreate,
    db: DbSession,
):

    service_service = ServiceService(db)

    return await service_service.create_service(data)


@router.patch(
    "/{service_id}",
    response_model=ServiceRead,
    status_code=status.HTTP_200_OK,
)
async def update_service(
    service_id: int,
    data: ServiceUpdate,
    db: DbSession,
):

    if not data.model_fields_set:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Необходимо передать хотя бы одно поле для обновления",
        )

    service_service = ServiceService(db)

    service = await service_service.update_service(
        service_id,
        data,
    )

    if service is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Услуга не найдена",
        )

    return service


@router.delete(
    "/{service_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_service(
    service_id: int,
    db: DbSession,
):

    service_service = ServiceService(db)

    try:
        deleted = await service_service.delete_service(service_id)

    except IntegrityError as err:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Невозможно удалить услугу: она используется в записях на приём",
        ) from err

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Услуга не найдена",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)