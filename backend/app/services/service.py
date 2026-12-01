from sqlalchemy.exc import SQLAlchemyError

from app.database.dao.service_dao import ServiceDao
from app.models.models import Service
from app.schemas.service import (
    ServiceCreate,
    ServiceUpdate,
    ServiceRead,
)
from app.services import BaseService


class ServiceService(BaseService[ServiceDao, ServiceRead]):

    def __init__(self, db):
        super().__init__(
            db,
            ServiceDao(db),
            ServiceRead,
        )

        self.load_list = []

    async def get_services(self, search: str | None = None):

        where_clause = []

        if search and search.strip():
            search_value = f"%{search.strip()}%"
            where_clause.append(Service.name.ilike(search_value))

        return await self.get_all(
            load=self.load_list,
            where_clause=where_clause,
        )

    async def get_service(self, service_id: int) -> ServiceRead | None:

        service = await self.dao.get_id(service_id)

        if service is None:
            return None

        return ServiceRead.model_validate(service)

    async def create_service(self, data: ServiceCreate) -> ServiceRead:

        try:
            service = await self.dao.create(data.model_dump())

            await self.session.commit()
            await self.session.refresh(service)

            return ServiceRead.model_validate(service)

        except SQLAlchemyError:
            await self.session.rollback()
            raise

    async def update_service(
        self,
        service_id: int,
        data: ServiceUpdate,
    ) -> ServiceRead | None:

        service = await self.dao.get_id(service_id)

        if service is None:
            return None

        update_data = data.model_dump(exclude_unset=True)

        if not update_data:
            return ServiceRead.model_validate(service)

        try:
            updated_service = await self.dao.update(
                data_dict=update_data,
                where_clause=[Service.id == service_id],
            )

            if updated_service is None:
                return None

            await self.session.commit()
            await self.session.refresh(updated_service)

            return ServiceRead.model_validate(updated_service)

        except SQLAlchemyError:
            await self.session.rollback()
            raise

    async def delete_service(self, service_id: int) -> bool:

        return await self.dao.delete_id(service_id)