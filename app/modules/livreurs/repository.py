from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.modules.livreurs.filters import Filters
from app.modules.livreurs.model import Livreur


def get_by_id(db: Session, item_id: int):
    return db.get(Livreur, item_id)


def get_all(db: Session, filters: Filters):
    query = select(Livreur)
    if filters.id_zone is not None:
        query = query.where(Livreur.id_zone == filters.id_zone)

    word = (filters.q or "").strip()
    if word:
        query = query.where(or_(
            Livreur.nom.icontains(word, autoescape=True),
            Livreur.prenom.icontains(word, autoescape=True),
            Livreur.telephone.icontains(word, autoescape=True),
            Livreur.vehicule.icontains(word, autoescape=True),
        ))

    # Only column names allowed by Filters can reach this line.
    column = getattr(Livreur, filters.sort_by)
    if filters.order == "desc":
        column = column.desc()

    query = query.order_by(column, Livreur.id)
    return db.scalars(query.offset(filters.offset).limit(filters.limit)).all()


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
