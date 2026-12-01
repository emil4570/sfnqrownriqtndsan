from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.params import Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connect import get_session
from app.dependencies.depends import WorkshopId
from app.models.enums import BuyOrSellStatus
from app.models.models import User
from app.schemas.order import OrderCreate, OrderResponse, OrderCreateNew
from app.services.order import OrderService

from app.dependencies.depends import get_current_user

router = APIRouter(
    prefix="/orders",
    tags=["orders"],
    responses={
        404: {"description": "Not found"},
    },
)


@router.get("/", status_code=status.HTTP_200_OK, response_model=list[OrderResponse])
async def get_orders(
    product: Annotated[int, Query()] | None = None,
    operation: BuyOrSellStatus | None = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    order_service = OrderService(db)
    if product and operation:
        result = await order_service.get_buy_sell_order(
            product, operation, current_user.workshop_id
        )
        return result

    result = await order_service.get_orders()
    return result



@router.get("/@me", status_code=status.HTTP_200_OK, response_model=list[OrderResponse])
async def get_my_orders(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
    kontr: Annotated[bool, Query()] = False,

):
    order_service = OrderService(db)
    orders = await order_service.get_my_orders(current_user.workshop_id, kontr)

    return orders
@router.post("/{id}/cancel", status_code=status.HTTP_200_OK, response_model=OrderResponse)
async def cancel_order(
    id:int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    order_service = OrderService(db)
    orders = await order_service.cancel_order(id=id,workshop_id=current_user.workshop_id)
    return orders

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=OrderResponse)
async def create_order(
    order_body: OrderCreateNew,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    order_service = OrderService(db)
    order = await order_service.create_order(order_body, current_user.workshop_id)
    return order


# TODO (27.10.2026): разобраться!!!
@router.patch("/{id}", status_code=status.HTTP_418_IM_A_TEAPOT)
async def update_order(id: int, current_user: User = Depends(get_current_user)):
    return


@router.post(
    "/{id}/accept", status_code=status.HTTP_200_OK, response_model=OrderResponse
)
async def accept_order(
    id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    order_service = OrderService(db)
    order = await order_service.accept_order(id, current_user.workshop_id)
    return order


@router.post(
    "/{id}/depart", status_code=status.HTTP_200_OK, response_model=OrderResponse
)
async def depart_order(
    id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    order_service = OrderService(db)
    order = await order_service.depart_order(id, current_user.workshop_id)
    return order


# @router.post(
#     "/{id}/delivered", status_code=status.HTTP_200_OK, response_model=OrderResponse
# )
# async def delivered_order(
#     id: int,
#     current_user: User = Depends(get_current_user),
#     db: AsyncSession = Depends(get_session),
# ):
#     order_service = OrderService(db)
#     order = await order_service.order_delivered(id, current_user.workshop_id)
#     return order


@router.post(
    "/{id}/receive", status_code=status.HTTP_200_OK, response_model=OrderResponse
)
async def receive_order(
    id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    order_service = OrderService(db)
    order = await order_service.receive_order(id, current_user.workshop_id)
    return order
