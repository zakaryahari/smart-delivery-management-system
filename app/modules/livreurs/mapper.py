from app.modules.livreurs.model import Livreur
from app.modules.livreurs.schema import LivreurResponse


def to_response(obj: Livreur) -> LivreurResponse:
    return LivreurResponse(
        id=obj.id,
        nom=obj.nom,
        prenom=obj.prenom,
        telephone=obj.telephone,
        vehicule=obj.vehicule,
        id_zone=obj.id_zone,
    )
