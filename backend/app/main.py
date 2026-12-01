from fastapi import FastAPI

from app.routes import (
    patient,
    doctor,
    service,
    appointment,
    schedule,
    dashboard,
)

app = FastAPI()
app.include_router(patient.router)
app.include_router(doctor.router)
app.include_router(service.router)
app.include_router(appointment.router)
app.include_router(schedule.router)
app.include_router(dashboard.router)


@app.get("/hello")
def hello_world():
    return {"hello": "world"}