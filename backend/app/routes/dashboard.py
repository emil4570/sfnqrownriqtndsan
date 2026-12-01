from typing import Annotated

from fastapi import APIRouter, Depends, status

from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connect import get_session

from app.services.dashboard import DashboardService

from app.schemas.dashboard import DashboardRead


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


DbSession = Annotated[
    AsyncSession,
    Depends(get_session),
]


@router.get(
    "",
    response_model=DashboardRead,
    status_code=status.HTTP_200_OK,
)
async def get_dashboard(db: DbSession):

    dashboard_service = DashboardService(db)

    return await dashboard_service.get_dashboard()