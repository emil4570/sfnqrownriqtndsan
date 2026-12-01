from pydantic import BaseModel, ConfigDict, Field


class DashboardRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    patients_count: int = Field(ge=0)
    doctors_count: int = Field(ge=0)
    services_count: int = Field(ge=0)
    appointments_today_count: int = Field(ge=0)
    scheduled_today_count: int = Field(ge=0)
    completed_today_count: int = Field(ge=0)