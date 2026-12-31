from datetime import datetime, timedelta, timezone
import jwt
from jwt.exceptions import InvalidTokenError
from settings import settings
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher
from pwdlib.hashers.bcrypt import BcryptHasher
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User
import uuid


hasher = PasswordHash((
    Argon2Hasher(),
    BcryptHasher(),
))


class InvalidCredentialsException(Exception):
    pass

class InvalidTokenException(Exception):
    pass




def hash_password(password: str) -> str:
    return hasher.hash(password)

def verify_password(
        plain_password: str,
        hashed_password: str
) -> bool:
    return hasher.verify(plain_password, hashed_password)

def create_access_token(
        user_id: uuid.UUID,
) -> str:
    if not isinstance(user_id, uuid.UUID):
        raise TypeError('User ID must be UUID')

    payload = {
        "sub": str(user_id),
        "exp": datetime.now(timezone.utc) + timedelta(minutes=settings.minutes)
    }

    return jwt.encode(
        payload,
        settings.secret_key,
        algorithm=settings.algorithm
    )


def decode_access_token(
        token: str
) -> dict:
    return jwt.decode(
        token,
        settings.secret_key,
        algorithms=[settings.algorithm]
    )

async def authenticate_user(
        db: AsyncSession,
        email: str,
        password: str

) -> dict[str, str]:
    statement = select(User).where(User.email == email)

    user = await db.scalar(statement)

    if user is None:
        raise InvalidCredentialsException('Invalid credentials')

    if not verify_password(password, user.hashed_password):
        raise InvalidCredentialsException('Invalid credentials')

    token = create_access_token(user.id)

    return {
        'access_token': token,
        'token_type': 'bearer'
    }

async def get_me(
        db: AsyncSession,
        token: str
) -> User:
    try:
        payload = decode_access_token(token)

        user_id = payload.get('sub')
        if user_id is None:
            raise InvalidTokenException('Invalid token')

        user_id = uuid.UUID(user_id)

        statement = select(User).where(User.id == user_id)

        user = await db.scalar(statement)
        if user is None:
            raise InvalidTokenException('Invalid token')

        return user

    except (InvalidTokenError, TypeError, ValueError) as exc:
        raise InvalidTokenException(f'Invalid token') from exc












