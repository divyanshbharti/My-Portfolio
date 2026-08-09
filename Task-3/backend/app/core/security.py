"""Password and JWT helpers used by the authentication layer."""

from datetime import datetime, timedelta, timezone

from jose import jwt
from passlib.context import CryptContext

from app.core.config import settings

password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Return a salted bcrypt hash; plaintext passwords are never stored."""
    return password_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Safely compare a supplied password with its stored hash."""
    return password_context.verify(password, password_hash)


def create_access_token(subject: str) -> str:
    """Create an expiring JWT whose subject is the user ID."""
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )
    return jwt.encode(
        {"sub": subject, "exp": expires_at},
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )
