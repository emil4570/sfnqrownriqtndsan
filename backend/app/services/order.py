from sqlalchemy.exc import SQLAlchemyError

from app.database.dao.order import OrderDao
from fastapi import HTTPException
from app.models import enums
from app.models.enums import OrderStatus
from pydantic import TypeAdapter
from app.schemas.order import OrderCreate, OrderResponse,OrderCreateNew
from app.services import BaseService
from app.services.product import ProductService
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status
from datetime import timezone, datetime, timedelta

from app.services.product_movement import ProductMovementService
from app.services.remain import RemainService


def is_workshop_order(workshop_id: int, order: OrderResponse):
    return order.workshop.id == workshop_id


class OrderService(BaseService[OrderDao, OrderResponse]):
    def __init__(self, db):
        super().__init__(db, OrderDao(db), OrderResponse)
        self.load_list = [
            self.dao.model.product,
            self.dao.model.workshop,
            self.dao.model.workshop_kontr,
        ]
        self.product_service = ProductService(self.session)
        self.remain_service = RemainService(self.session)
        self.product_movement_service = ProductMovementService(self.session)

    async def get_active_orders(self):
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        where_clause = [self.dao.model.status == OrderStatus.ACTIVE,self.dao.model.until_date>= now]

        result = await self.dao.get_list(self.load_list, where_clause)

        return [TypeAdapter(OrderResponse).validate_python(order) for order in result]
    @staticmethod
    def get_buyer_seller_id(order: OrderResponse):

        if not order.workshop_kontr:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="!!!You cannot accept this order!!",
            )

        match order.buy_or_sell:
            case enums.BuyOrSellStatus.BUY:
                buyer_id = order.workshop.id
                seller_id = order.workshop_kontr.id

            case enums.BuyOrSellStatus.SELL:
                seller_id = order.workshop.id
                buyer_id = order.workshop_kontr.id

        return buyer_id, seller_id

    @staticmethod
    def validate_order(
        order: OrderResponse,
        workshop_id: int,
        required_workshop_id: int,
        order_status: enums.OrderStatus,
    ):

        if required_workshop_id != workshop_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="This is not your order"
            )

        if order.status != order_status:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot accept this order!!",
            )

    async def _update_order_status(self, order_id: int, new_status: enums.OrderStatus):
        result = await self.dao.update(
            {self.dao.model.status: new_status},
            load=self.load_list,
            where_clause=[self.dao.model.id == order_id],
        )

        if not result:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT)

        return result

    async def get_order_or_error(self, order_id):
        order = await self.get_by_id(order_id, load=self.load_list)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Order not found"
            )
        return order

    async def get_orders(self):
        orders = await self.dao.get_list(self.load_list)
        return TypeAdapter(list[OrderResponse]).validate_python(orders)

    async def get_my_orders(self, workshop_id: int, is_kontr: bool):
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        if is_kontr:
            where_clause = [self.dao.model.workshop_id_kontr == workshop_id]
        else:
            where_clause = [self.dao.model.workshop_id == workshop_id]
        try:
            await self.dao.update(data_dict={"status": OrderStatus.CANCELED},where_clause=[self.dao.model.until_date<=now])
            await self.session.commit()
        except SQLAlchemyError as err:
            await self.session.rollback()
            raise err
        orders = await self.dao.get_list(load=self.load_list, where_clause=where_clause, order_field=self.dao.model.id)
        return TypeAdapter(list[OrderResponse]).validate_python(orders)

    async def get_buy_sell_order(
        self, product_id: int, operation: enums.BuyOrSellStatus, workshop_id: int
    ):
        await self.product_service.get_product_or_error(product_id)

        where_clause = [
            self.dao.model.buy_or_sell == operation,
            self.dao.model.product_id == product_id,
            self.dao.model.status == enums.OrderStatus.ACTIVE,
            self.dao.model.workshop_id != workshop_id,
        ]

        result = await self.dao.get_list(self.load_list, where_clause)
        return TypeAdapter(list[OrderResponse]).validate_python(result)

    async def cancel_order(self,id:int,workshop_id:int):
        try:
            order = await self.dao.get_id(id_find=id,where_clause=[self.dao.model.workshop_id == workshop_id])
            if order is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
            if (order.status == OrderStatus.ACTIVE):
                res = await self.dao.update(
                    data_dict={self.dao.model.status: enums.OrderStatus.CANCELED}, load=self.load_list,
                    where_clause=[self.dao.model.id == id])
            else:
                raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Order with id {order.id} isn't active",
            )
            await self.session.commit()
            return TypeAdapter(OrderResponse).validate_python(res)
        except SQLAlchemyError as err:
            await self.session.rollback()
            raise err

    async def create_order(self, order_body: OrderCreateNew, workshop_id: int):

        product = await self.product_service.get_product_or_error(order_body.product_id)

        match order_body.buy_or_sell:
            case enums.BuyOrSellStatus.SELL:
                # чел продает - чек остатки
                remain = await self.remain_service.get_remain_by_product(
                    product.id, workshop_id
                )

                if remain.quantity < order_body.quantity:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="There aren’t enough items in stock",
                    )

        try:
            data = order_body.model_dump()
            data["workshop_id"] = workshop_id
            result = await self.dao.create(data, load=self.load_list)
            await self.dao.session.commit()

        except Exception:
            await self.dao.session.rollback()
            raise

        return TypeAdapter(OrderResponse).validate_python(result)

    async def accept_order(self, order_id: int, workshop_id: int):

        # TODO (28.10.2026): Доделать!!!!
        # TODO (29.10.2026): Возможность принимать на меньшее количество!!!!
        # TODO (30.10.2026): Импедентность!

        order = await self.get_order_or_error(order_id)
        if order.workshop.id == workshop_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot accept your own order",
            )

        if order.status != enums.OrderStatus.ACTIVE or order.workshop_kontr:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot accept this order",
            )

        buyer_id: int
        seller_id: int

        match order.buy_or_sell:
            case enums.BuyOrSellStatus.BUY:
                buyer_id = order.workshop.id
                seller_id = workshop_id

            case enums.BuyOrSellStatus.SELL:
                seller_id = order.workshop.id
                buyer_id = workshop_id
        try:
            await self.product_movement_service.add_row(
                buyer_id,
                order_id,
                order.product.id,
                0,
                order.quantity,
                enums.MovementReason.RESERVED,
            )

            await self.product_movement_service.add_row(
                seller_id,
                order_id,
                order.product.id,
                -order.quantity,
                +order.quantity,
                enums.MovementReason.RESERVED,
            )

            #  Payload остатков UPDATE
            buyer_remains_payload = {
                self.remain_service.dao.model.reserved_quantity: self.remain_service.dao.model.reserved_quantity
                + order.quantity
            }

            seller_remains_payload = {
                self.remain_service.dao.model.reserved_quantity: self.remain_service.dao.model.reserved_quantity
                + order.quantity,
                self.remain_service.dao.model.quantity: self.remain_service.dao.model.quantity
                - order.quantity,
            }

            update_2 = await self.remain_service.dao.update(
                buyer_remains_payload,
                where_clause=[
                    self.remain_service.dao.model.workshop_id == buyer_id,
                    self.remain_service.dao.model.product_id == order.product.id,
                ],
            )

            update_1 = await self.remain_service.dao.update(
                seller_remains_payload,
                where_clause=[
                    self.remain_service.dao.model.workshop_id == seller_id,
                    self.remain_service.dao.model.product_id == order.product.id,
                ],
            )

            if (not update_1) or (not update_2):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="cannot update remains"
                )

            result = await self.dao.update(
                {
                    self.dao.model.status: enums.OrderStatus.RESERVED,
                    self.dao.model.workshop_id_kontr: workshop_id,
                },
                load=self.load_list,
                where_clause=[self.dao.model.id == order.id],
            )

            await self.dao.session.commit()
            return TypeAdapter(OrderResponse).validate_python(result)

        except Exception:
            await self.dao.session.rollback()
            raise

    async def depart_order(self, order_id: int, workshop_id: int):

        order = await self.get_order_or_error(order_id)
        buyer_id, seller_id = self.get_buyer_seller_id(order)
        self.validate_order(order, workshop_id, seller_id, enums.OrderStatus.RESERVED)

        try:
            await self.product_movement_service.add_row(
                seller_id,
                order_id,
                order.product.id,
                0,
                -order.quantity,
                enums.MovementReason.IN_DELIVERY,
            )

            payload = {
                self.remain_service.dao.model.reserved_quantity: self.remain_service.dao.model.reserved_quantity
                - order.quantity,
            }

            await self.remain_service.dao.update(
                payload,
                where_clause=[
                    self.remain_service.dao.model.workshop_id == workshop_id,
                    self.remain_service.dao.model.product_id == order.product.id,
                ],
            )

            result = await self._update_order_status(
                order.id, enums.OrderStatus.AWAITING_RECEIVE
            )

            await self.dao.session.commit()

            return TypeAdapter(OrderResponse).validate_python(result)

        except Exception:
            await self.dao.session.rollback()
            raise

    async def order_delivered(self, order_id: int, workshop_id: int):
        order = await self.get_order_or_error(order_id)
        buyer_id, seller_id = self.get_buyer_seller_id(order)

        self.validate_order(
            order, workshop_id, seller_id, enums.OrderStatus.IN_DELIVERY
        )

        try:
            result = await self._update_order_status(
                order.id, enums.OrderStatus.AWAITING_RECEIVE
            )

            await self.dao.session.commit()
            return TypeAdapter(OrderResponse).validate_python(result)

        except Exception:
            await self.dao.session.rollback()
            raise

    async def receive_order(self, order_id: int, workshop_id: int):

        order = await self.get_order_or_error(order_id)
        buyer_id, seller_id = self.get_buyer_seller_id(order)
        self.validate_order(
            order, workshop_id, buyer_id, enums.OrderStatus.AWAITING_RECEIVE
        )

        try:
            await self.product_movement_service.add_row(
                buyer_id,
                order.id,
                order.product.id,
                order.quantity,
                -order.quantity,
                enums.MovementReason.RECEIVED,
            )

            update_result = await self.remain_service.dao.update(
                {
                    self.remain_service.dao.model.quantity: self.remain_service.dao.model.quantity
                    + order.quantity,
                    self.remain_service.dao.model.reserved_quantity: self.remain_service.dao.model.reserved_quantity
                    - order.quantity,
                },
                where_clause=[
                    self.remain_service.dao.model.product_id == order.product.id,
                    self.remain_service.dao.model.workshop_id == buyer_id,
                ],
            )

            result = await self.dao.update(
                {
                    self.dao.model.status: enums.OrderStatus.FULFILLED,
                },
                load=self.load_list,
                where_clause=[
                    self.dao.model.id == order.id,
                ],
            )

            if not update_result or not result:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT)

            await self.session.commit()
            return TypeAdapter(OrderResponse).validate_python(result)

        except Exception:
            await self.dao.session.rollback()
            raise
