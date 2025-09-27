from pydantic import BaseModel
from typing import Optional, List

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    ok: bool
    token: str

class Employee(BaseModel):
    employee_id: str
    name: str
    email: str
    phone: str
    aadhaar: str
    age: str
    dob: str  # YYYY-MM-DD
    gender: str
    photo_availability: str
    department: str
    address: str

class AttendanceRecord(BaseModel):
    employee_id: str
    name: str
    arrival_time: str
    data_contained: Optional[str] = None
