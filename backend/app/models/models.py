from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    String,
    Integer,
    Date,
    DateTime,
    Numeric,
    Text,
    ForeignKey,
    Enum,
    CheckConstraint,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connect import Base
from .enums import AppointmentStatus, DoctorPosition


# Для сохранения именно значений StrEnum в PostgreSQL
def enum_values(enum_class):
    return [item.value for item in enum_class]


# =========================
# Patient
# =========================

class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(150))
    birth_date: Mapped[date] = mapped_column(Date)
    phone: Mapped[str] = mapped_column(String(20))
    email: Mapped[str | None] = mapped_column(String(100), nullable=True)

    appointments: Mapped[list["Appointment"]] = relationship(
        back_populates="patient"
    )


# =========================
# Doctor
# =========================

class Doctor(Base):
    __tablename__ = "doctors"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(150))
    position: Mapped[DoctorPosition] = mapped_column(
        Enum(
            DoctorPosition,
            name="doctor_position",
            values_callable=enum_values,
        )
    )
    phone: Mapped[str] = mapped_column(String(20))

    appointments: Mapped[list["Appointment"]] = relationship(
        back_populates="doctor"
    )


# =========================
# Service
# =========================

class Service(Base):
    __tablename__ = "services"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(150))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    appointments: Mapped[list["Appointment"]] = relationship(
        back_populates="service"
    )


# =========================
# Appointment
# =========================

class Appointment(Base):
    __tablename__ = "appointments"

    __table_args__ = (
        CheckConstraint(
            "end_time > start_time",
            name="check_appointment_time",
        ),
        Index(
            "ix_appointments_doctor_time",
            "doctor_id",
            "start_time",
            "end_time",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    patient_id: Mapped[int] = mapped_column(
        ForeignKey("patients.id", ondelete="RESTRICT")
    )

    doctor_id: Mapped[int] = mapped_column(
        ForeignKey("doctors.id", ondelete="RESTRICT")
    )

    service_id: Mapped[int] = mapped_column(
        ForeignKey("services.id", ondelete="RESTRICT")
    )

    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    status: Mapped[AppointmentStatus] = mapped_column(
        Enum(
            AppointmentStatus,
            name="appointment_status",
            values_callable=enum_values,
        ),
        default=AppointmentStatus.SCHEDULED,
    )

    complaints: Mapped[str | None] = mapped_column(Text, nullable=True)
    diagnosis: Mapped[str | None] = mapped_column(Text, nullable=True)
    recommendations: Mapped[str | None] = mapped_column(Text, nullable=True)

    patient: Mapped["Patient"] = relationship(
        back_populates="appointments"
    )

    doctor: Mapped["Doctor"] = relationship(
        back_populates="appointments"
    )

    service: Mapped["Service"] = relationship(
        back_populates="appointments"
    )