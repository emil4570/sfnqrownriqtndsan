from app.database.dao.base_dao import BaseDao
from app.models.models import Service


class ServiceDao(BaseDao[Service]):
    model = Service
