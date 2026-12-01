from datetime import date
from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    Query,
    status,
)

from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connect import get_session

from app.services.schedule import ScheduleService

from app.schemas.schedule import (
    ScheduleDayRead,
    ScheduleWeekRead,
)


router = APIRouter(
    prefix="/schedule",
    tags=["Schedule"],
)


DbSession = Annotated[
    AsyncSession,
    Depends(get_session),
]


@router.get(
    "/day",
    response_model=ScheduleDayRead,
    status_code=status.HTTP_200_OK,
)
async def get_schedule_day(
    db: DbSession,
    day: date = Query(alias="date"),
    doctor_id: int | None = Query(default=None, gt=0),
):

    schedule_service = ScheduleService(db)

    return await schedule_service.get_day(day, doctor_id)


@router.get(
    "/week",
    response_model=ScheduleWeekRead,
    status_code=status.HTTP_200_OK,
)
async def get_schedule_week(
    db: DbSession,
    day: date = Query(alias="date"),
    doctor_id: int | None = Query(default=None, gt=0),
):

    schedule_service = ScheduleService(db)

    return await schedule_service.get_week(day, doctor_id)