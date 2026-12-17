from app.modules.destinataires.model import Destinataire
from app.modules.destinataires.schema import DestinataireResponse


def to_response(obj: Destinataire) -> DestinataireResponse:
    return DestinataireResponse(
        id=obj.id,
        nom=obj.nom,
        prenom=obj.prenom,
        email=obj.email,
        telephone=obj.telephone,
        adresse=obj.adresse,
    )
