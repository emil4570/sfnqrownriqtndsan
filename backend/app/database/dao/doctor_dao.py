from app.database.dao.base_dao import BaseDao
from app.models.models import Doctor


class DoctorDao(BaseDao[Doctor]):
    model = Doctor
