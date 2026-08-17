import bcrypt
import jwt
import os

from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from fastapi import HTTPException


load_dotenv()

MEDCARE_SECRET_KEY = os.getenv("MEDCARE_SECRET_KEY")


def hash_password(password: str) -> str:

    password_bytes = password.encode("utf-8")

    salt = bcrypt.gensalt()

    hashed = bcrypt.hashpw(
        password_bytes,
        salt
    )

    return hashed.decode("utf-8")


def verify_password(
    password: str,
    hashed_password: str
) -> bool:

    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )


def create_access_token(
    username: str,
    role: str
):

    now = datetime.now(timezone.utc)

    exp = now + timedelta(minutes=20)

    payload = {
        "sub": username,
        "role": role,
        "iat": now,
        "exp": exp
    }

    token = jwt.encode(
        payload,
        MEDCARE_SECRET_KEY,
        algorithm="HS256"
    )

    return token


def decode_access_token(token: str):

    try:

        payload = jwt.decode(
            token,
            MEDCARE_SECRET_KEY,
            algorithms=["HS256"]
        )

        return payload

    except jwt.ExpiredSignatureError:

        raise HTTPException(
            status_code=401,
            detail="Token đã hết hạn"
        )

    except jwt.InvalidTokenError:

        raise HTTPException(
            status_code=401,
            detail="Token không hợp lệ"
        )