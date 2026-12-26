from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.auth.model import Utilisateur


def get_by_email(db: Session, email: str) -> Utilisateur | None:
    return db.scalar(
        select(Utilisateur).where(Utilisateur.email == email.strip().lower())
    )


def get_by_id(db: Session, user_id: int) -> Utilisateur | None:
    return db.get(Utilisateur, user_id)


def create(db: Session, data: dict) -> Utilisateur:
    user = Utilisateur(**data)
    db.add(user)
    db.flush()
    return user
