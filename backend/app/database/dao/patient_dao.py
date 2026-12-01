from app.database.dao.base_dao import BaseDao
from app.models.models import Patient


class PatientDao(BaseDao[Patient]):
    model = Patient
