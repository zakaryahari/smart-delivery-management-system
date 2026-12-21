from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.modules.zones.filters import Filters
from app.modules.zones.model import Zone


def get_by_id(db: Session, item_id: int):
    return db.get(Zone, item_id)


def get_all(db: Session, filters: Filters):
    query = select(Zone)

    word = (filters.q or "").strip()
    if word:
        query = query.where(or_(
            Zone.nom.icontains(word, autoescape=True),
            Zone.code_postal.icontains(word, autoescape=True),
        ))

    # Only column names allowed by Filters can reach this line.
    column = getattr(Zone, filters.sort_by)
    if filters.order == "desc":
        column = column.desc()

    query = query.order_by(column, Zone.id)
    return db.scalars(query.offset(filters.offset).limit(filters.limit)).all()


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
