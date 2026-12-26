import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.database.session import get_db
from app.modules.auth import repository
from app.modules.auth.model import Role, Utilisateur

bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> Utilisateur:
    if credentials is None:
        raise UnauthorizedError("Authentification requise")
    try:
        claims = decode_access_token(credentials.credentials)
    except (
        jwt.InvalidTokenError,
        TypeError,
        ValueError,
        OverflowError,
    ) as exc:
        raise UnauthorizedError("Jeton invalide ou expiré") from exc
    user = repository.get_by_id(db, int(claims["sub"]))
    if user is None or not user.actif:
        raise UnauthorizedError("Compte indisponible")
    # Le rôle en base reste la référence, même avec un ancien JWT.
    return user


def require_roles(*roles: Role):
    def check(user: Utilisateur = Depends(get_current_user)) -> Utilisateur:
        if user.role not in roles:
            raise ForbiddenError("Permission insuffisante")
        return user

    return check
