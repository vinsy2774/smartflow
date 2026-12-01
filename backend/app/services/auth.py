from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.core.security import verify_password


def authenticate_user(
    db: Session,
    email: str,
    password: str
) -> User | None:

    # Normalize the email
    email = email.strip().lower()

    # Find the user in PostgreSQL
    statement = select(User).where(
        User.email == email
    )

    user = db.scalar(statement)

    # Check whether the user exists
    if user is None:
        return None

    # Check whether the account is active
    if not user.is_active:
        return None

    # Verify the password
    if not verify_password(
        password,
        user.hashed_password
    ):
        return None

    return user