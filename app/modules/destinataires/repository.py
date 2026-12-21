from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.modules.destinataires.filters import Filters
from app.modules.destinataires.model import Destinataire


def get_by_id(db: Session, item_id: int):
    return db.get(Destinataire, item_id)


def get_all(db: Session, filters: Filters):
    query = select(Destinataire)

    word = (filters.q or "").strip()
    if word:
        query = query.where(or_(
            Destinataire.nom.icontains(word, autoescape=True),
            Destinataire.prenom.icontains(word, autoescape=True),
            Destinataire.email.icontains(word, autoescape=True),
            Destinataire.telephone.icontains(word, autoescape=True),
        ))

    # Only column names allowed by Filters can reach this line.
    column = getattr(Destinataire, filters.sort_by)
    if filters.order == "desc":
        column = column.desc()

    query = query.order_by(column, Destinataire.id)
    return db.scalars(query.offset(filters.offset).limit(filters.limit)).all()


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
