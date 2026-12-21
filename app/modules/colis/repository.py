from sqlalchemy import case, or_, select
from sqlalchemy.orm import Session

from app.modules.colis.filters import Filters
from app.modules.colis.model import Colis


def get_by_id(db: Session, item_id: int):
    return db.get(Colis, item_id)


def get_by_tracking(db: Session, numero_suivi: str):
    return db.scalar(select(Colis).where(Colis.numero_suivi == numero_suivi))


def get_all(db: Session, filters: Filters):
    query = select(Colis)
    if filters.statut is not None:
        query = query.where(Colis.statut == filters.statut)
    if filters.priorite is not None:
        query = query.where(Colis.priorite == filters.priorite)
    if filters.id_zone is not None:
        query = query.where(Colis.id_zone == filters.id_zone)
    if filters.id_client_expediteur is not None:
        query = query.where(Colis.id_client_expediteur == filters.id_client_expediteur)
    if filters.id_livreur is not None:
        query = query.where(Colis.id_livreur == filters.id_livreur)
    if filters.ville is not None:
        query = query.where(Colis.ville_destination.icontains(filters.ville.strip(), autoescape=True))

    word = (filters.q or "").strip()
    if word:
        query = query.where(or_(
            Colis.description.icontains(word, autoescape=True),
            Colis.numero_suivi.icontains(word, autoescape=True),
            Colis.ville_destination.icontains(word, autoescape=True),
        ))

    # Only column names allowed by Filters can reach this line.
    column = getattr(Colis, filters.sort_by)
    if filters.sort_by == "priorite":
        column = case((Colis.priorite == "haute", 3), (Colis.priorite == "normale", 2), else_=1)
    if filters.order == "desc":
        column = column.desc()

    query = query.order_by(column, Colis.id)
    return db.scalars(query.offset(filters.offset).limit(filters.limit)).all()


def create(db: Session, data: dict):
    obj = Colis(**data)
    db.add(obj)
    db.flush()
    return obj


def update(db: Session, obj: Colis, data: dict):
    for field, value in data.items():
        setattr(obj, field, value)
    return obj


def delete(db: Session, obj: Colis):
    db.delete(obj)


def has_incompatible_assignment(db: Session, id_livreur: int, id_zone: int):
    query = select(Colis.id).where(
        Colis.id_livreur == id_livreur,
        Colis.id_zone != id_zone,
    ).limit(1)
    return db.scalar(query) is not None
