from app.database.dao.base_dao import BaseDao
from app.models.models import Service


class OrderDao(BaseDao[Service]):
    model = Service
