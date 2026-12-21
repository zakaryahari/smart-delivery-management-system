from app.modules.historique.model import HistoriqueLivraison
from app.modules.historique.schema import HistoriqueResponse


def to_response(obj: HistoriqueLivraison) -> HistoriqueResponse:
    return HistoriqueResponse(
        id=obj.id,
        id_colis=obj.id_colis,
        statut=obj.statut,
        date_changement=obj.date_changement,
        commentaire=obj.commentaire,
    )
