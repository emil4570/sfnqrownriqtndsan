from enum import StrEnum


class AppointmentStatus(StrEnum):
    SCHEDULED = "scheduled"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class DoctorPosition(StrEnum):
    THERAPIST = "therapist"
    SURGEON = "surgeon"
    ORTHODONTIST = "orthodontist"
    ORTHOPEDIST = "orthopedist"
    PERIODONTIST = "periodontist"
    HYGIENIST = "hygienist"