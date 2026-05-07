from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import jwt, JWTError
from app.config import get_settings
import hashlib
import bcrypt
import secrets

settings = get_settings()


def _prepare_password(password:str) -> str:
    """HASH with SHA-256 first to bypass bcrypt's 72-byte limit"""
    return hashlib.sha256(password.encode()).hexdigest()

def hash_password(password: str) -> str:
    return bcrypt.hashpw(_prepare_password(password).encode(), bcrypt.gensalt()).decode()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(_prepare_password(plain_password).encode(), hashed_password.encode())

def create_access_token(data:dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)

    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)

def decode_access_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        email:str = payload.get("sub")
        role: str = payload.get("role")
        if email is None:
            return None
        return {"email": email, "role": role}
    except JWTError:
        return None

def create_refresh_token() -> str:
    return secrets.token_urlsafe(64)

def is_refresh_token_expired(expires_at) -> bool:
    return datetime.now(timezone.utc) > expires_at.replace(tzinfo = timezone.utc)