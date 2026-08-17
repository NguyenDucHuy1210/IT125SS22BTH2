from enum import Enum


class MedicalRole(str, Enum):
    doctor = "doctor"
    pharmacist = "pharmacist"