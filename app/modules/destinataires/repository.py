from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.destinataires.model import Destinataire


def get_by_id(db: Session, item_id: int):
    return db.get(Destinataire, item_id)


def get_all(db: Session, offset: int, limit: int):
    query = select(Destinataire).order_by(Destinataire.id).offset(offset).limit(limit)
    return db.scalars(query).all()


def create(db: Session, data: dict):
    obj = Destinataire(**data)
    db.add(obj)
    return obj


def update(db: Session, obj: Destinataire, data: dict):
    for field, value in data.items():
        setattr(obj, field, value)
    return obj


def delete(db: Session, obj: Destinataire):
    db.delete(obj)
