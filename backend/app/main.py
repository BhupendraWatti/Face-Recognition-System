import hashlib
from typing import List, Optional

import mysql.connector
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware

from .deps import get_db
from .models import LoginRequest, LoginResponse, Employee, AttendanceRecord
from .settings import settings
from .crypto import crypto

app = FastAPI(title="Face Recognition Backend API")

# CORS for React dev servers
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def sha256(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/auth/login", response_model=LoginResponse)
def login(req: LoginRequest, db = Depends(get_db)):
    cur = db.cursor()
    cur.execute(
        "SELECT 1 FROM admin WHERE username=%s AND password_hash=%s",
        (req.username, sha256(req.password)),
    )
    row = cur.fetchone()
    cur.close()
    if not row:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    # TODO: replace with real JWT token later
    return LoginResponse(ok=True, token="dev-token")

@app.get("/employees", response_model=List[Employee])
def list_employees(db = Depends(get_db)):
    cur = db.cursor()
    cur.execute(
        """
        SELECT employee_id, name, email, phone, aadhaar, age, dob, gender,
               photo_availability, department, address
        FROM employees
        """
    )
    rows = cur.fetchall()
    cur.close()

    employees: List[Employee] = []
    for r in rows:
        employees.append(
            Employee(
                employee_id=r[0],
                name=crypto.decrypt(r[1]),
                email=crypto.decrypt(r[2]),
                phone=crypto.decrypt(r[3]),
                aadhaar=crypto.decrypt(r[4]),
                age=crypto.decrypt(r[5]),
                dob=crypto.decrypt(r[6]) if r[6] else "",
                gender=crypto.decrypt(r[7]),
                photo_availability=crypto.decrypt(r[8]),
                department=crypto.decrypt(r[9]),
                address=crypto.decrypt(r[10]),
            )
        )
    return employees

@app.post("/employees", status_code=201)
def create_employee(emp: Employee, db = Depends(get_db)):
    cur = db.cursor()
    cur.execute("SELECT id FROM employees WHERE employee_id=%s", (emp.employee_id,))
    if cur.fetchone():
        cur.close()
        raise HTTPException(status_code=409, detail="Employee already exists")

    cur.execute(
        """
        INSERT INTO employees (employee_id, name, email, phone, aadhaar, age, dob, gender,
            photo_availability, department, address)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """,
        (
            emp.employee_id,
            crypto.encrypt(emp.name),
            crypto.encrypt(emp.email),
            crypto.encrypt(emp.phone),
            crypto.encrypt(emp.aadhaar),
            crypto.encrypt(emp.age),
            crypto.encrypt(emp.dob),
            crypto.encrypt(emp.gender),
            crypto.encrypt(emp.photo_availability),
            crypto.encrypt(emp.department),
            crypto.encrypt(emp.address),
        ),
    )
    db.commit()
    cur.close()
    return {"ok": True}

@app.put("/employees/{employee_id}")
def update_employee(employee_id: str, emp: Employee, db = Depends(get_db)):
    cur = db.cursor()
    cur.execute(
        """
        UPDATE employees SET name=%s, email=%s, phone=%s, aadhaar=%s, age=%s,
               dob=%s, gender=%s, photo_availability=%s, department=%s, address=%s
        WHERE employee_id=%s
        """,
        (
            crypto.encrypt(emp.name),
            crypto.encrypt(emp.email),
            crypto.encrypt(emp.phone),
            crypto.encrypt(emp.aadhaar),
            crypto.encrypt(emp.age),
            crypto.encrypt(emp.dob),
            crypto.encrypt(emp.gender),
            crypto.encrypt(emp.photo_availability),
            crypto.encrypt(emp.department),
            crypto.encrypt(emp.address),
            employee_id,
        ),
    )
    db.commit()
    cur.close()
    return {"ok": True}

@app.delete("/employees/{employee_id}")
def delete_employee(employee_id: str, db = Depends(get_db)):
    cur = db.cursor()
    cur.execute("DELETE FROM employees WHERE employee_id=%s", (employee_id,))
    db.commit()
    cur.close()
    return {"ok": True}

@app.get("/attendance", response_model=List[AttendanceRecord])
def get_attendance(
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    db = Depends(get_db),
):
    cur = db.cursor(dictionary=True)
    # Filter by date range if provided
    cur.execute(
        """
        SELECT employee_id, name, arrival_time, data_contained
        FROM employee_attendance
        WHERE (%s IS NULL OR arrival_time >= %s)
          AND (%s IS NULL OR arrival_time <= %s)
        ORDER BY arrival_time DESC
        """,
        (date_from, date_from, date_to, date_to),
    )
    rows = cur.fetchall()
    cur.close()
    # Decrypt name if needed
    result: List[AttendanceRecord] = []
    for r in rows:
        result.append(
            AttendanceRecord(
                employee_id=str(r["employee_id"]),
                name=crypto.decrypt(r["name"]) if r.get("name") else "",
                arrival_time=r["arrival_time"].strftime("%Y-%m-%d %H:%M:%S") if r.get("arrival_time") else "",
                data_contained=r.get("data_contained"),
            )
        )
    return result
