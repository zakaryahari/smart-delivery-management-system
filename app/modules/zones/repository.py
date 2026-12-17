from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.zones.model import Zone


def get_by_id(db: Session, item_id: int):
    return db.get(Zone, item_id)


def get_all(db: Session, offset: int, limit: int):
    query = select(Zone).order_by(Zone.id).offset(offset).limit(limit)
    return db.scalars(query).all()


def create(db: Session, data: dict):
    obj = Zone(**data)
    db.add(obj)
    return obj


def update(db: Session, obj: Zone, data: dict):
    for field, value in data.items():
        setattr(obj, field, value)
    return obj


def delete(db: Session, obj: Zone):
    db.delete(obj)
