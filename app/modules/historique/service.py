from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.modules.colis import repository as colis_repository
from app.modules.historique import repository, mapper


def get_history(db: Session, id_colis: int, user):
    from app.modules.colis.service import check_ownership

    obj = colis_repository.get_by_id(db, id_colis)
    if obj is None:
        raise NotFoundError("Colis introuvable")
    check_ownership(obj, user)
    return [
        mapper.to_response(item)
        for item in repository.get_by_colis(db, id_colis)
    ]
