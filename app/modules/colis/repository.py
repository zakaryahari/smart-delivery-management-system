from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.colis.model import Colis


def get_by_id(db: Session, item_id: int):
    return db.get(Colis, item_id)


def get_by_tracking(db: Session, numero_suivi: str):
    return db.scalar(select(Colis).where(Colis.numero_suivi == numero_suivi))


def get_all(
    db: Session, offset: int, limit: int,
    id_livreur: int | None = None,
    id_client_expediteur: int | None = None,
):
    query = select(Colis)
    if id_livreur is not None:
        query = query.where(Colis.id_livreur == id_livreur)
    if id_client_expediteur is not None:
        query = query.where(Colis.id_client_expediteur == id_client_expediteur)
    query = query.order_by(Colis.id).offset(offset).limit(limit)
    return db.scalars(query).all()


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
