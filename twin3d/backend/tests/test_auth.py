"""Tests for JWT Authentication logic."""
from datetime import datetime, timedelta
from jose import JWTError, jwt as jose_jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError


def test_password_hashing():
    """Test argon2 password hashing and verification."""
    password_hasher = PasswordHasher()
    
    # Hash a password
    hashed = password_hasher.hash("mypassword123")
    assert isinstance(hashed, str)
    assert len(hashed) > 20
    
    # Verify correct password
    assert password_hasher.verify(hashed, "mypassword123")
    
    # Verify wrong password raises error
    try:
        password_hasher.verify(hashed, "wrongpassword")
        assert False, "Should have raised VerifyMismatchError"
    except VerifyMismatchError:
        pass


def test_jwt_token_creation():
    """Test JWT token creation and decoding."""
    SECRET_KEY = "test-secret-key"
    ALGORITHM = "HS256"
    
    # Create token
    data = {"sub": "1", "email": "test@example.com"}
    access_token = jose_jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)
    assert isinstance(access_token, str)
    
    # Decode token
    payload = jose_jwt.decode(access_token, SECRET_KEY, algorithms=[ALGORITHM])
    assert payload["sub"] == "1"
    assert payload["email"] == "test@example.com"


def test_jwt_token_expiry():
    """Test JWT token expiry."""
    SECRET_KEY = "test-secret-key"
    ALGORITHM = "HS256"
    
    data = {"sub": "1"}
    expires = datetime.utcnow() + timedelta(minutes=15)
    data.update({"exp": expires, "iat": datetime.utcnow()})
    
    token = jose_jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)
    payload = jose_jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    
    # Token should be valid
    assert "exp" in payload
    assert "iat" in payload


def test_verify_password_edge_cases():
    """Test password verification edge cases."""
    password_hasher = PasswordHasher()
    
    # Different passwords should not verify
    hashed = password_hasher.hash("password1")
    try:
        password_hasher.verify(hashed, "password2")
        assert False, "Should have raised VerifyMismatchError"
    except VerifyMismatchError:
        pass


def test_multiple_password_hashes_different():
    """Test that hashing the same password twice produces different results."""
    password_hasher = PasswordHasher()
    hash1 = password_hasher.hash("testpassword")
    hash2 = password_hasher.hash("testpassword")
    assert hash1 != hash2  # Argon2 includes salt, so hashes should differ
    
    # Both should verify the same password
    assert password_hasher.verify(hash1, "testpassword")
    assert password_hasher.verify(hash2, "testpassword")

