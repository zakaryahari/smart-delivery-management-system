from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from app.modules.auth import mapper, repository
from app.modules.auth.model import Role
from app.modules.auth.schema import (
    Login,
    Register,
    TokenResponse,
    UserResponse,
)
from app.modules.clients import repository as client_repository


def register(db: Session, data: Register) -> UserResponse:
    if repository.get_by_email(db, data.email):
        raise ConflictError("Compte déjà existant")
    try:
        profile = client_repository.create(
            db, data.model_dump(exclude={"password"})
        )
        db.flush()
        user = repository.create(
            db,
            {
                "email": data.email,
                "mot_de_passe_hash": hash_password(data.password),
                "role": Role.CLIENT_EXPEDITEUR,
                "id_client_expediteur": profile.id,
            },
        )
        db.commit()
        db.refresh(user)
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError("Compte déjà existant") from exc
    except Exception:
        db.rollback()
        raise
    return mapper.to_response(user)


def login(db: Session, data: Login) -> TokenResponse:
    user = repository.get_by_email(db, data.email)
    if user is None or not verify_password(
        data.password, user.mot_de_passe_hash
    ):
        raise UnauthorizedError("Identifiants invalides")
    if not user.actif:
        raise UnauthorizedError("Identifiants invalides")
    return TokenResponse(access_token=create_access_token(user))
