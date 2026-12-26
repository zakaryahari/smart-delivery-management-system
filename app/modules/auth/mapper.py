from app.modules.auth.model import Utilisateur
from app.modules.auth.schema import UserResponse


def to_response(user: Utilisateur) -> UserResponse:
    return UserResponse(
        id=user.id,
        email=user.email,
        role=user.role,
        actif=user.actif,
        id_livreur=user.id_livreur,
        id_client_expediteur=user.id_client_expediteur,
    )
