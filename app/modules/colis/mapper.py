from app.modules.colis.model import Colis
from app.modules.colis.schema import (
    ColisResponse,
    EtapeSuivi,
    PublicStatut,
    SuiviResponse,
)
from app.modules.historique.model import HistoriqueLivraison


def to_response(obj: Colis) -> ColisResponse:
    return ColisResponse(
        id=obj.id,
        numero_suivi=obj.numero_suivi,
        description=obj.description,
        poids=obj.poids,
        statut=obj.statut,
        priorite=obj.priorite,
        ville_destination=obj.ville_destination,
        id_livreur=obj.id_livreur,
        id_client_expediteur=obj.id_client_expediteur,
        id_destinataire=obj.id_destinataire,
        id_zone=obj.id_zone,
        preuve_livraison=bool(obj.chemin_preuve_livraison),
        date_creation=obj.date_creation,
    )


def to_suivi(
    obj: Colis, historique: list[HistoriqueLivraison]
) -> SuiviResponse:
    return SuiviResponse(
        numero_suivi=obj.numero_suivi,
        statut=obj.statut,
        ville_destination=obj.ville_destination,
        historique=[
            EtapeSuivi(
                statut=item.statut, date_changement=item.date_changement
            )
            for item in historique
        ],
    )


def to_public_statut(
    obj: Colis, history: list[HistoriqueLivraison]
) -> PublicStatut:
    timestamp = history[-1].date_changement if history else obj.date_creation
    return PublicStatut(
        statut=obj.statut,
        derniere_mise_a_jour=timestamp,
        ville_destination=obj.ville_destination,
    )
