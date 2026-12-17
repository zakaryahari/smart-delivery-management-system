from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.clients.model import ClientExpediteur


def get_by_id(db: Session, item_id: int):
    return db.get(ClientExpediteur, item_id)


def get_all(db: Session, offset: int, limit: int):
    query = select(ClientExpediteur).order_by(ClientExpediteur.id).offset(offset).limit(limit)
    return db.scalars(query).all()


def create(db: Session, data: dict):
    obj = ClientExpediteur(**data)
    db.add(obj)
    return obj


def update(db: Session, obj: ClientExpediteur, data: dict):
    for field, value in data.items():
        setattr(obj, field, value)
    return obj


def delete(db: Session, obj: ClientExpediteur):
    db.delete(obj)
