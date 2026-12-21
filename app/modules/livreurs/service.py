import logging

from sqlalchemy.orm import Session

from app.modules.livreurs.filters import Filters
from app.core.exceptions import BusinessError, NotFoundError
from app.modules.livreurs import repository, mapper
from app.modules.livreurs.schema import LivreurCreate, LivreurUpdate
from app.modules.zones import repository as zone_repository
from app.modules.colis import repository as colis_repository

logger = logging.getLogger(__name__)


def get_or_404(db: Session, item_id: int):
    obj = repository.get_by_id(db, item_id)
    if obj is None:
        raise NotFoundError("Livreur introuvable")
    return obj


def get_all(db: Session, filters: Filters):
    rows = repository.get_all(db, filters)
    return [mapper.to_response(row) for row in rows]


def get_one(db: Session, item_id: int):
    return mapper.to_response(get_or_404(db, item_id))


def create(db: Session, data: LivreurCreate):
    if zone_repository.get_by_id(db, data.id_zone) is None:
        raise NotFoundError("Zone introuvable")
    obj = repository.create(db, data.model_dump())
    db.commit()
    db.refresh(obj)
    logger.info("Création livreur id=%s", obj.id)
    return mapper.to_response(obj)


def update(db: Session, item_id: int, data: LivreurUpdate):
    obj = get_or_404(db, item_id)
    changes = data.model_dump(exclude_unset=True)
    if any(value is None for value in changes.values()):
        raise BusinessError("Les champs modifiés ne peuvent pas être null")
    if "id_zone" in changes and zone_repository.get_by_id(db, changes["id_zone"]) is None:
        raise NotFoundError("Zone introuvable")
    if "id_zone" in changes and changes["id_zone"] != obj.id_zone:
        if colis_repository.has_incompatible_assignment(db, obj.id, changes["id_zone"]):
            raise BusinessError("Le livreur a des colis affectés dans son ancienne zone")
    repository.update(db, obj, changes)
    db.commit()
    db.refresh(obj)
    logger.info("Modification livreur id=%s", obj.id)
    return mapper.to_response(obj)


def delete(db: Session, item_id: int):
    obj = get_or_404(db, item_id)
    repository.delete(db, obj)
    db.commit()
    logger.info("Suppression livreur id=%s", item_id)
