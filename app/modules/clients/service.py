import logging

from sqlalchemy.orm import Session

from app.modules.clients.filters import Filters
from app.core.exceptions import BusinessError, NotFoundError
from app.modules.clients import repository, mapper
from app.modules.clients.schema import ClientExpediteurCreate, ClientExpediteurUpdate

logger = logging.getLogger(__name__)


def get_or_404(db: Session, item_id: int):
    obj = repository.get_by_id(db, item_id)
    if obj is None:
        raise NotFoundError("Client introuvable")
    return obj


def get_all(db: Session, filters: Filters):
    rows = repository.get_all(db, filters)
    return [mapper.to_response(row) for row in rows]


def get_one(db: Session, item_id: int):
    return mapper.to_response(get_or_404(db, item_id))


def create(db: Session, data: ClientExpediteurCreate):
    obj = repository.create(db, data.model_dump())
    db.commit()
    db.refresh(obj)
    logger.info("Création client id=%s", obj.id)
    return mapper.to_response(obj)


def update(db: Session, item_id: int, data: ClientExpediteurUpdate):
    obj = get_or_404(db, item_id)
    changes = data.model_dump(exclude_unset=True)
    if any(value is None for value in changes.values()):
        raise BusinessError("Les champs modifiés ne peuvent pas être null")
    repository.update(db, obj, changes)
    db.commit()
    db.refresh(obj)
    logger.info("Modification client id=%s", obj.id)
    return mapper.to_response(obj)


def delete(db: Session, item_id: int):
    obj = get_or_404(db, item_id)
    repository.delete(db, obj)
    db.commit()
    logger.info("Suppression client id=%s", item_id)
