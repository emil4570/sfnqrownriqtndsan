from abc import ABC
from typing import Type, Optional
from pydantic import TypeAdapter, BaseConfig, BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import InstrumentedAttribute

from app.database.connect import Base
from app.database.dao.base_dao import BaseDao


class BaseService[T: BaseDao, R: BaseModel](ABC):
    dao: T

    def __init__(
        self, db: AsyncSession, dao: BaseDao, r_model: type[BaseModel | R]
    ) -> None:
        self.session = db
        self.dao = dao
        self.r_model = r_model

    async def get_all(
        self,
        load: list[InstrumentedAttribute] | None = None,
        where_clause: list | None = None,
    ) -> list[R]:

        result = await self.dao.get_list(load, where_clause)
        return TypeAdapter(list[self.r_model]).validate_python(result)  # type: ignore

    async def get_by_id(
        self, id: int, load: list[InstrumentedAttribute] | None = None
    ) -> R:

        result = await self.dao.get_id(id, load)
        return TypeAdapter(Optional[self.r_model]).validate_python(result)  # type: ignore
