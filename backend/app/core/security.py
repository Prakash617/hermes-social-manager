import os
from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

ALGORITHM = "HS256"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_token(token: str):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


def encrypt_secret(value: str) -> str:
    """Simple symmetric encryption placeholder. In production, use Fernet or AES-GCM with key rotation."""
    from cryptography.fernet import Fernet
    key = settings.ENCRYPTION_KEY.encode()
    # Pad key to 32 bytes for Fernet
    fernet_key = Fernet.generate_key() if len(key) != 32 else key
    # Note: For production, store the key securely and use it consistently
    f = Fernet(fernet_key)
    return f.encrypt(value.encode()).decode()


def decrypt_secret(encrypted_value: str) -> str:
    from cryptography.fernet import Fernet
    key = settings.ENCRYPTION_KEY.encode()
    fernet_key = key if len(key) == 32 else Fernet.generate_key()
    f = Fernet(fernet_key)
    return f.decrypt(encrypted_value.encode()).decode()
