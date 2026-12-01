from datetime import datetime, timezone
from typing import Annotated

from annotated_types import Gt, Lt
from pydantic import BaseModel, ConfigDict, field_validator

from app.models.enums import BuyOrSellStatus, OrderStatus
from app.schemas.product import ProductResponse
from app.schemas.workshop import Workshop


class BaseOrder(BaseModel):
    quantity: int


class OrderResponse(BaseOrder):
    buy_or_sell: BuyOrSellStatus
    product: ProductResponse
    workshop: Workshop
    workshop_kontr: Workshop | None = None
    id: int
    status: OrderStatus
    created_at: datetime
    until_date: datetime | None = None
    model_config = ConfigDict(from_attributes=True)


class OrderShortResponse(BaseOrder):
    buy_or_sell: BuyOrSellStatus
    product_id: int
    workshop_id: int
    workshop_kontr_id: int | None = None
    id: int
    status: OrderStatus
    model_config = ConfigDict(from_attributes=True)


class OrderCreateNew(BaseOrder):
    product_id: int
    buy_or_sell: BuyOrSellStatus
    until_date: datetime | None = None
    @field_validator("until_date")
    @classmethod
    def check_until_date(cls, value):
        if value is None:
            return None
        if value.tzinfo is not None:
            value = value.astimezone(timezone.utc).replace(tzinfo=None)

        now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
        if value <= now_utc:
            raise ValueError("Дата истечения заявки должна быть в будущем")

        return value



class OrderCreate(BaseOrder):
    product_id: int
    buy_or_sell: BuyOrSellStatus




