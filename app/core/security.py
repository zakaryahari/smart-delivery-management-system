from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

from app.core.config import settings
from app.modules.auth.model import Utilisateur

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    try:
        return password_hash.verify(password, hashed_password)
    except (ValueError, UnknownHashError):
        return False


def create_access_token(user: Utilisateur) -> str:
    expiration = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )
    return jwt.encode(
        {"sub": str(user.id), "role": user.role.value, "exp": expiration},
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> dict:
    claims = jwt.decode(
        token,
        settings.jwt_secret_key.get_secret_value(),
        algorithms=[settings.jwt_algorithm],
        options={"require": ["sub", "role", "exp"]},
    )
    if not isinstance(claims["sub"], str) or not claims["sub"].isdigit():
        raise jwt.InvalidTokenError("Sujet invalide")
    if int(claims["sub"]) <= 0 or claims["role"] not in (
        "GESTIONNAIRE",
        "LIVREUR",
        "CLIENT_EXPEDITEUR",
    ):
        raise jwt.InvalidTokenError("Claims invalides")
    return claims
