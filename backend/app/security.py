"""Security utilities for authentication and cryptography."""
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
import pyotp
import jwt
from datetime import datetime, timedelta
from typing import Optional, Dict
from app.config import settings
import hashlib

password_hasher = PasswordHasher(
    time_cost=2, memory_cost=65536, parallelism=4, hash_len=32, salt_len=16
)

def hash_password(password: str) -> str:
    """Argon2id hash with OWASP recommended parameters."""
    return password_hasher.hash(password)

def verify_password(password: str, password_hash: str) -> bool:
    try:
        password_hasher.verify(password_hash, password)
        return True
    except VerifyMismatchError:
        return False

def generate_totp_secret() -> str:
    """TOTP secret compatible with authenticator apps."""
    return pyotp.random_base32()

def verify_totp(secret: str, token: str) -> bool:
    """Verify 6-digit TOTP with 1 time step tolerance."""
    totp = pyotp.TOTP(secret)
    return totp.verify(token, valid_window=1)

def create_access_token(user_id: str, expires_delta: Optional[timedelta] = None) -> str:
    """JWT access token with minimal claims (sub, exp, iat)."""
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.JWT_EXPIRATION_MINUTES)
    
    to_encode = {
        "sub": str(user_id),
        "exp": expire,
        "iat": datetime.utcnow()
    }
    
    return jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

def decode_access_token(token: str) -> Optional[Dict]:
    """Decode JWT - verifies signature and expiration."""
    try:
        return jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return None

def hash_token(token: str) -> str:
    """SHA256 hash for token revocation checking."""
    return hashlib.sha256(token.encode()).hexdigest()
