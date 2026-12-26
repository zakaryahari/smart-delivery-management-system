from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.modules.colis.schema import PublicStatut
from app.modules.colis.service import get_public_statut

router = APIRouter(prefix="/public/colis", tags=["Suivi public"])


@router.get("/{id}/statut", response_model=PublicStatut)
def public_statut(id: int, db: Session = Depends(get_db)):
    return get_public_statut(db, id)
