from app.modules.clients.model import ClientExpediteur
from app.modules.clients.schema import ClientExpediteurResponse


def to_response(obj: ClientExpediteur) -> ClientExpediteurResponse:
    return ClientExpediteurResponse(
        id=obj.id,
        nom=obj.nom,
        prenom=obj.prenom,
        email=obj.email,
        telephone=obj.telephone,
        adresse=obj.adresse,
    )
