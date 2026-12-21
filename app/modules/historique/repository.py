from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.modules.historique.model import HistoriqueLivraison


def create(db: Session, id_colis: int, statut: str, commentaire: str | None = None):
    obj = HistoriqueLivraison(
        id_colis=id_colis,
        statut=statut,
        commentaire=commentaire,
    )
    db.add(obj)
    return obj


def get_by_colis(db: Session, id_colis: int):
    query = select(HistoriqueLivraison).where(
        HistoriqueLivraison.id_colis == id_colis
    ).order_by(HistoriqueLivraison.date_changement, HistoriqueLivraison.id)
    return db.scalars(query).all()


def delete_by_colis(db: Session, id_colis: int):
    query = delete(HistoriqueLivraison).where(HistoriqueLivraison.id_colis == id_colis)
    db.execute(query)
