from fastapi import FastAPI, HTTPException, Header

from database import medical_users

from schemas import (
    MedicalRegisterRequest,
    MedicalLoginRequest,
    PrescriptionRequest
)

from BTH2.sevices import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)


app = FastAPI(
    title="MedCare API"
)



@app.post("/api/v1/medical/register")
def medical_register(
    data: MedicalRegisterRequest
):

    if data.username in medical_users:

        raise HTTPException(
            status_code=400,
            detail="Username đã tồn tại"
        )

    hashed_password = hash_password(
        data.password
    )

    medical_users[data.username] = {
        "username": data.username,
        "password": hashed_password,
        "role": data.role.value
    }

    return {
        "message": "Đăng ký thành công",
        "data": {
            "username": data.username,
            "role": data.role.value
        }
    }



@app.post("/api/v1/medical/login")
def medical_login(
    data: MedicalLoginRequest
):

    user = medical_users.get(
        data.username
    )

    if not user:

        raise HTTPException(
            status_code=401,
            detail="Thông tin đăng nhập không chính xác"
        )

    if not verify_password(
        data.password,
        user["password"]
    ):

        raise HTTPException(
            status_code=401,
            detail="Thông tin đăng nhập không chính xác"
        )

    token = create_access_token(
        user["username"],
        user["role"]
    )

    return {
        "message": "Đăng nhập thành công",
        "access_token": token,
        "token_type": "Bearer",
        "expires_in": 1200
    }


@app.post("/api/v1/prescriptions")
def create_prescription(
    data: PrescriptionRequest,
    authorization: str | None = Header(
        default=None
    )
):

    if not authorization:

        raise HTTPException(
            status_code=401,
            detail="Token không hợp lệ"
        )

    if not authorization.startswith("Bearer "):

        raise HTTPException(
            status_code=401,
            detail="Token không hợp lệ"
        )

    token = authorization.replace(
        "Bearer ",
        ""
    )

    payload = decode_access_token(token)

    if payload.get("role") != "doctor":

        raise HTTPException(
            status_code=403,
            detail="Bạn không có quyền thực hiện chức năng này"
        )

    return {
        "message": "Tạo đơn thuốc thành công",
        "doctor": payload.get("sub"),
        "data": {
            "patient_name": data.patient_name,
            "medicine": data.medicine,
            "quantity": data.quantity
        }
    }



@app.get("/api/v1/prescriptions/view")
def view_prescriptions(
    authorization: str | None = Header(
        default=None
    )
):

    if not authorization:

        raise HTTPException(
            status_code=401,
            detail="Token không hợp lệ"
        )

    if not authorization.startswith("Bearer "):

        raise HTTPException(
            status_code=401,
            detail="Token không hợp lệ"
        )

    token = authorization.replace(
        "Bearer ",
        ""
    )

    payload = decode_access_token(token)

    role = payload.get("role")

    if role not in [
        "doctor",
        "pharmacist"
    ]:

        raise HTTPException(
            status_code=403,
            detail="Bạn không có quyền truy cập"
        )

    return {
        "message": "Xem đơn thuốc thành công",
        "user": payload.get("sub"),
        "role": role,
        "data": [
            {
                "patient_name": "Nguyen Van A",
                "medicine": "Paracetamol",
                "quantity": 10
            }
        ]
    }