from abc import ABC
from typing import Generic, TypeVar

from sqlalchemy import delete, insert, select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import InstrumentedAttribute, selectinload

from app.database.connect import Base

ModelType = TypeVar("ModelType", bound=Base)  # Объявляем переменную типа (TypeVar).


class BaseDao(ABC, Generic[ModelType]):

    model: type[ModelType]  # подсказка какого типа обьект будет лежать в model

    # в model передаем orm модель, ну то есть класс где у нас колонки бд

    def __init__(self, db: AsyncSession) -> None:
        self.session = db  # получаем готовую сессию в нашу переменную

    async def get_id(
        self,
        id_find: int,
        load: list[InstrumentedAttribute] | None = None,
        where_clause: list | None = None,
    ) -> ModelType | None:
        statement = select(self.model).where(self.model.id == id_find)

        if load:
            statement = statement.options(*[selectinload(i) for i in load])
        if where_clause:
            statement = statement.where(*where_clause)

        return await self.session.scalar(statement)

    async def get_list(
        self,
        load: list[InstrumentedAttribute] | None = None,
        where_clause: list | None = None,
        order_field: InstrumentedAttribute | None = None,
    ) -> list[ModelType] | None:
        statement = select(self.model)

        if load:
            statement = statement.options(*[selectinload(i) for i in load])

        if where_clause:
            statement = statement.where(*where_clause)

        if order_field:
            statement = statement.order_by(order_field)
        result = await self.session.scalars(statement)

        # scalars - используется когда мы ожидаем много строк из бд
        # он выполняет запрос и превращает ответ в специальный иттератор

        return list(
            result.all()
        )  # превращаем в список так так в роутер мы передаем обьекты python
        # result.all() - вытаскивает все обьекты из нашего иттератора result

    async def delete_id(self, id_find: int) -> None:
        try:
            statement = delete(self.model).where(self.model.id == id_find)
            result = await self.session.execute(statement)
            # execute в отличие от scalar  возвращает не строку, а технический отчет об удалении
            await self.session.commit()
            return (
                result.rowcount > 0
            )  # что то типо отчета о том что удаление прошло успешно
        except SQLAlchemyError as err:
            await self.session.rollback()
            # откат базы данных к состоянию,
            # которое было до начала текущей транзакции
            raise err  # выбрасывает её дальше вверх по коду

    async def create(
        self, data_dict: dict, load: list[InstrumentedAttribute] | None = None
    ) -> ModelType:
        statement = insert(self.model).values(data_dict).returning(self.model)

        if load:
            statement = statement.options(*[selectinload(i) for i in load])
        result = await self.session.scalar(statement)
        return result

    async def update(
        self,
        data_dict: dict,
        load: list[InstrumentedAttribute] | None = None,
        where_clause: list | None = None,
    ) -> ModelType:
        statement = update(self.model).values(data_dict).returning(self.model)

        if load:
            statement = statement.options(*[selectinload(i) for i in load])

        if where_clause:
            statement = statement.where(*where_clause)

        result = await self.session.scalar(statement)
        return result
