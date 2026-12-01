from app.database.dao.base_dao import BaseDao
from app.models.models import Appointment


class OrderDao(BaseDao[Appointment]):
    model = Appointment
