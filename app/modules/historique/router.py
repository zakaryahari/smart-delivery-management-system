from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.model import Utilisateur

from app.database.session import get_db
from app.modules.historique import service
from app.modules.historique.schema import HistoriqueResponse

router = APIRouter(prefix="/api/v1/colis", tags=["Historique"])


@router.get("/{id_colis}/historique", response_model=list[HistoriqueResponse])
def get_history(
    id_colis: int,
    db: Session = Depends(get_db),
    user: Utilisateur = Depends(get_current_user),
):
    return service.get_history(db, id_colis, user)
