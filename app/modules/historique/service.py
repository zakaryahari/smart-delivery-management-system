from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.modules.colis import repository as colis_repository
from app.modules.historique import repository, mapper


def get_history(db: Session, id_colis: int):
    if colis_repository.get_by_id(db, id_colis) is None:
        raise NotFoundError("Colis introuvable")
    return [mapper.to_response(item) for item in repository.get_by_colis(db, id_colis)]
