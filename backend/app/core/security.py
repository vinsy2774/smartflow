from datetime import datetime, timedelta, timezone

import jwt
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash

from app.core.config import settings


# Password hashing
password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    return password_hash.verify(
        plain_password,
        hashed_password
    )


# JWT token generation
def create_access_token(user_id: int) -> str:

    # Get the current UTC time
    now = datetime.now(timezone.utc)

    # Calculate token expiration
    expire = now + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    # Create JWT payload
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": expire
    }

    # Generate signed JWT
    token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

    return token

def verify_access_token(token: str) -> int | None:
    try:
        # Decode and verify the JWT
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            options={"require": ["sub", "iat", "exp"]}
        )

        # Extract the user ID
        user_id = payload.get("sub")

        # Validate the user ID
        if not isinstance(user_id, str):
            return None

        if not user_id.isdecimal():
            return None

        user_id = int(user_id)

        if user_id <= 0:
            return None

        return user_id

    except (InvalidTokenError, ValueError):
        return None