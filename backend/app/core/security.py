from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
import bcrypt
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.backends import default_backend
import os
import base64
from app.config import settings
from app.core.exceptions import EncryptionError, AuthenticationError

# AES-256-GCM encryption
def get_encryption_key() -> bytes:
    """Get encryption key from settings and ensure it's 32 bytes"""
    key = settings.ENCRYPTION_KEY.encode('utf-8')
    if len(key) < 32:
        # Pad the key to 32 bytes
        key = key.ljust(32, b'\0')
    return key[:32]  # Ensure exactly 32 bytes for AES-256


def encrypt_password(password: str) -> str:
    """
    Encrypt password using AES-256-GCM
    Returns: base64-encoded string in format: nonce:ciphertext:tag
    """
    try:
        key = get_encryption_key()
        aesgcm = AESGCM(key)
        nonce = os.urandom(12)  # 96-bit nonce for GCM

        plaintext = password.encode('utf-8')
        ciphertext = aesgcm.encrypt(nonce, plaintext, None)

        # Combine nonce and ciphertext (ciphertext includes tag)
        encrypted = nonce + ciphertext

        # Return base64-encoded result
        return base64.b64encode(encrypted).decode('utf-8')
    except Exception as e:
        raise EncryptionError(f"Failed to encrypt password: {str(e)}")


def decrypt_password(encrypted_password: str) -> str:
    """
    Decrypt password using AES-256-GCM
    Input: base64-encoded string in format: nonce:ciphertext:tag
    """
    try:
        key = get_encryption_key()
        aesgcm = AESGCM(key)

        # Decode base64
        encrypted = base64.b64decode(encrypted_password)

        # Extract nonce (first 12 bytes) and ciphertext (rest)
        nonce = encrypted[:12]
        ciphertext = encrypted[12:]

        # Decrypt
        plaintext = aesgcm.decrypt(nonce, ciphertext, None)

        return plaintext.decode('utf-8')
    except Exception as e:
        raise EncryptionError(f"Failed to decrypt password: {str(e)}")


# Password hashing for user authentication
def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    password_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash"""
    password_bytes = plain_password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    return bcrypt.checkpw(password_bytes, hashed_bytes)


# JWT token handling
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create JWT access token
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")
    return encoded_jwt


def verify_token(token: str) -> dict:
    """
    Verify and decode JWT token
    Returns: decoded payload
    Raises: AuthenticationError if invalid
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        return payload
    except JWTError as e:
        raise AuthenticationError(f"Invalid token: {str(e)}")


def get_token_subject(token: str) -> Optional[str]:
    """
    Get the subject (usually user_id) from a token
    """
    try:
        payload = verify_token(token)
        return payload.get("sub")
    except AuthenticationError:
        return None
