import os
from datetime import datetime, timedelta, timezone
import jwt

def _jwt_secret() -> str:
    secret = os.getenv("JWT_SECRET")
    if not secret:
        raise RuntimeError("JWT_SECRET missing in environment")
    return secret

def _jwt_expires_minutes() -> int:
    try:
        return int(os.getenv("JWT_EXPIRES_MIN", "60"))
    except ValueError:
        return 60

def create_access_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    exp = now + timedelta(minutes=_jwt_expires_minutes())
    payload = {
        "sub": str(user_id),
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
        "type": "access",
    }
    return jwt.encode(payload, _jwt_secret(), algorithm="HS256")

def decode_token(token: str) -> dict:
    return jwt.decode(token, _jwt_secret(), algorithms=["HS256"])
