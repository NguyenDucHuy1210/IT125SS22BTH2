from pydantic import BaseModel
from models import MedicalRole


class MedicalRegisterRequest(BaseModel):
    username: str
    password: str
    role: MedicalRole


class MedicalLoginRequest(BaseModel):
    username: str
    password: str


class PrescriptionRequest(BaseModel):
    patient_name: str
    medicine: str
    quantity: int