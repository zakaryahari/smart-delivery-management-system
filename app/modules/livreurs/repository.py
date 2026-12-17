from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.livreurs.model import Livreur


def get_by_id(db: Session, item_id: int):
    return db.get(Livreur, item_id)


def get_all(db: Session, offset: int, limit: int):
    query = select(Livreur).order_by(Livreur.id).offset(offset).limit(limit)
    return db.scalars(query).all()


def create(db: Session, data: dict):
    obj = Livreur(**data)
    db.add(obj)
    return obj


def update(db: Session, obj: Livreur, data: dict):
    for field, value in data.items():
        setattr(obj, field, value)
    return obj


def delete(db: Session, obj: Livreur):
    db.delete(obj)
