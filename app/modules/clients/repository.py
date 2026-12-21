from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.modules.clients.filters import Filters
from app.modules.clients.model import ClientExpediteur


def get_by_id(db: Session, item_id: int):
    return db.get(ClientExpediteur, item_id)


def get_all(db: Session, filters: Filters):
    query = select(ClientExpediteur)

    word = (filters.q or "").strip()
    if word:
        query = query.where(or_(
            ClientExpediteur.nom.icontains(word, autoescape=True),
            ClientExpediteur.prenom.icontains(word, autoescape=True),
            ClientExpediteur.email.icontains(word, autoescape=True),
            ClientExpediteur.telephone.icontains(word, autoescape=True),
        ))

    # Only column names allowed by Filters can reach this line.
    column = getattr(ClientExpediteur, filters.sort_by)
    if filters.order == "desc":
        column = column.desc()

    query = query.order_by(column, ClientExpediteur.id)
    return db.scalars(query.offset(filters.offset).limit(filters.limit)).all()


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
