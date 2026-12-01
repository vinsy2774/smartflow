from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.models.user import User
from app.core.security import verify_access_token


# Extract bearer tokens from HTTP requests
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login"
)


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)]
) -> User:

    # Exception for authentication failures
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )

    # Verify the JWT and extract user ID
    user_id = verify_access_token(token)

    if user_id is None:
        raise credentials_exception

    # Retrieve user from PostgreSQL
    user = db.get(User, user_id)

    # Reject nonexistent or inactive users
    if user is None or not user.is_active:
        raise credentials_exception

    return user