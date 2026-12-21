from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.modules.historique import service
from app.modules.historique.schema import HistoriqueResponse

router = APIRouter(prefix="/api/v1/colis", tags=["Historique"])


@router.get("/{id_colis}/historique", response_model=list[HistoriqueResponse])
def get_history(id_colis: int, db: Session = Depends(get_db)):
    return service.get_history(db, id_colis)
