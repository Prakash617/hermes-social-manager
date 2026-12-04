import base64
import hashlib
import logging
import threading
import time
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from cryptography.fernet import Fernet
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

logger = logging.getLogger(__name__)

# Argon2id password hashing (backed by argon2-cffi, ARM64 compatible)
pwd_context = CryptContext(
    schemes=["argon2"],
    deprecated="auto",
    argon2__type="ID",
)

ALGORITHM = "HS256"
TOKEN_TYPE_ACCESS = "access"
TOKEN_TYPE_REFRESH = "refresh"

# Token revocation store: prefers Redis, falls back to thread-safe in-memory TTL store
_REVOKED_PREFIX = "auth:revoked:jti:"
_memory_revoked_jtis: dict[str, float] = {}
_memory_lock = threading.Lock()
_redis_client: Any = None
_redis_initialized = False


def _get_redis_client() -> Any:
    """Lazily initialize Redis client for token revocation; return None if unavailable."""
    global _redis_client, _redis_initialized
    if _redis_initialized:
        return _redis_client
    _redis_initialized = True
    try:
        import redis

        client = redis.Redis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            socket_connect_timeout=1,
            socket_timeout=1,
        )
        client.ping()
        _redis_client = client
    except Exception:
        logger.debug("Redis unavailable for token revocation; using in-memory fallback.")
        _redis_client = None
    return _redis_client


def _cleanup_memory_blacklist(now: float) -> None:
    expired = [jti for jti, exp_ts in _memory_revoked_jtis.items() if exp_ts <= now]
    for jti in expired:
        _memory_revoked_jtis.pop(jti, None)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain-text password against an Argon2id hash."""
    if not plain_password or not hashed_password:
        return False
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except (ValueError, TypeError):
        return False


def get_password_hash(password: str) -> str:
    """Hash a plain-text password using Argon2id."""
    return pwd_context.hash(password)


def create_access_token(
    data: dict[str, Any],
    expires_delta: Optional[timedelta] = None,
) -> str:
    """Create a signed HS256 JWT access token."""
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    expire = now + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update(
        {
            "exp": expire,
            "iat": now,
            "jti": str(uuid.uuid4()),
            "type": TOKEN_TYPE_ACCESS,
        }
    )
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(
    data: dict[str, Any],
    expires_delta: Optional[timedelta] = None,
) -> str:
    """Create a signed HS256 JWT refresh token."""
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    expire = now + (
        expires_delta
        if expires_delta is not None
        else timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )
    to_encode.update(
        {
            "exp": expire,
            "iat": now,
            "jti": str(uuid.uuid4()),
            "type": TOKEN_TYPE_REFRESH,
        }
    )
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> Optional[dict[str, Any]]:
    """Decode and validate an HS256 JWT token. Returns None if invalid or expired."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


def revoke_token(payload: dict[str, Any]) -> None:
    """Revoke a decoded JWT by its jti until its expiration timestamp."""
    jti = payload.get("jti")
    if not jti:
        return

    exp = payload.get("exp")
    now = time.time()
    if isinstance(exp, (int, float)):
        ttl = max(int(exp - now), 1)
        exp_ts = float(exp)
    else:
        ttl = settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400
        exp_ts = now + ttl

    client = _get_redis_client()
    if client is not None:
        try:
            client.setex(f"{_REVOKED_PREFIX}{jti}", ttl, "1")
            return
        except Exception:
            logger.debug("Redis setex failed during token revocation; falling back to memory.")

    with _memory_lock:
        _cleanup_memory_blacklist(now)
        _memory_revoked_jtis[jti] = exp_ts


def is_token_revoked(jti: Optional[str]) -> bool:
    """Check whether a token jti has been revoked."""
    if not jti:
        return False

    client = _get_redis_client()
    if client is not None:
        try:
            return bool(client.exists(f"{_REVOKED_PREFIX}{jti}"))
        except Exception:
            logger.debug("Redis exists failed during revocation check; falling back to memory.")

    now = time.time()
    with _memory_lock:
        _cleanup_memory_blacklist(now)
        exp_ts = _memory_revoked_jtis.get(jti)
        return exp_ts is not None and exp_ts > now


def _derive_fernet_key() -> bytes:
    """Derive a deterministic 32-byte URL-safe base64 Fernet key from settings.ENCRYPTION_KEY."""
    digest = hashlib.sha256(settings.ENCRYPTION_KEY.encode("utf-8")).digest()
    return base64.urlsafe_b64encode(digest)


def encrypt_secret(value: str) -> str:
    """Encrypt a sensitive string using Fernet symmetric encryption."""
    f = Fernet(_derive_fernet_key())
    return f.encrypt(value.encode("utf-8")).decode("utf-8")


def decrypt_secret(encrypted_value: str) -> str:
    """Decrypt a Fernet-encrypted string."""
    f = Fernet(_derive_fernet_key())
    return f.decrypt(encrypted_value.encode("utf-8")).decode("utf-8")
