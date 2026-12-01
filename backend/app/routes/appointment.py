from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connect import get_session

router = APIRouter(
    prefix="/appointments",
    tags=["appointments"],
    responses={
        404: {"description": "Not found"},
    },
)

@router.get("/", status_code=status.HTTP_200_OK, response_model=list[None])
async def get_orders(
    db: AsyncSession = Depends(get_session),
): ...