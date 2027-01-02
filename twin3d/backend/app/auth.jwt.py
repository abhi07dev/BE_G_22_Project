"""JWT authentication for Twin3D backend."""

import time
from datetime import datetime, timedelta
from typing import Optional

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from jose import JWTError, jwt as jose_jwt

from .schemas import UserInDB, UserLogin, Token

# Password hasher instance
password_hasher = PasswordHasher()

# JWT settings
SECRET_KEY = "twin3d-super-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    try:
        password_hasher.verify(hashed_password, plain_password)
        return True
    except VerifyMismatchError:
        return False


def get_password_hash(password: str) -> str:
    """Hash a password using argon2."""
    return password_hasher.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "iat": datetime.utcnow()})
    encoded_jwt = jose_jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """Decode and validate a JWT access token."""
    try:
        payload = jose_jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


async def get_current_user(
    token: str = ...  # Will be provided by dependency injection
) -> Optional[UserInDB]:
    """Get the current user from JWT token."""
    payload = decode_access_token(token)
    if payload is None:
        return None
    
    user_id: str = payload.get("sub")
    if user_id is None:
        return None
    
    # In a real implementation, fetch user from database
    # For now, return a minimal user object
    return UserInDB(
        id=int(user_id),
        email="",  # Would fetch from DB
        role="user"  # Would fetch from DB
    )


def authenticate_user(email: str, password: str, user_repo) -> Optional[UserInDB]:
    """Authenticate a user with email and password."""
    user = user_repo.get_by_email(email)
    if user is None:
        return None
    
    try:
        if verify_password(password, user.password_hash):
            return user
    except Exception:
        pass
    
    return None


# Dependency for FastAPI JWT authentication
async def get_token_header(authorization: str = ...) -> str:
    """Extract JWT token from Authorization header."""
    if authorization and authorization.startswith("Bearer "):
        return authorization[7:]
    return ""

