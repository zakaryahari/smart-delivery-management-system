from fastapi import APIRouter, Depends, File, Response, UploadFile
from sqlalchemy.orm import Session

from app.modules.colis.filters import Filters
from app.database.session import get_db
from app.modules.colis import service
from app.modules.colis.schema import (
    ColisCreate, ColisUpdate, ColisResponse, Affectation, StatutUpdate, SuiviResponse,
)

router = APIRouter(prefix="/api/v1/colis", tags=["Colis"])


@router.get("", response_model=list[ColisResponse])
def get_all(filters: Filters = Depends(), db: Session = Depends(get_db)):
    return service.get_all(db, filters)


@router.get("/suivi/{numero_suivi}", response_model=SuiviResponse)
def get_tracking(numero_suivi: str, db: Session = Depends(get_db)):
    return service.get_tracking(db, numero_suivi)


@router.get("/{item_id}", response_model=ColisResponse)
def get_one(item_id: int, db: Session = Depends(get_db)):
    return service.get_one(db, item_id)


@router.post("", response_model=ColisResponse, status_code=201)
def create(data: ColisCreate, db: Session = Depends(get_db)):
    return service.create(db, data)


@router.patch("/{item_id}", response_model=ColisResponse)
def update(item_id: int, data: ColisUpdate, db: Session = Depends(get_db)):
    return service.update(db, item_id, data)


@router.patch("/{item_id}/livreur", response_model=ColisResponse)
def assign_driver(item_id: int, data: Affectation, db: Session = Depends(get_db)):
    return service.assign_driver(db, item_id, data)


@router.patch("/{item_id}/statut", response_model=ColisResponse)
def change_status(item_id: int, data: StatutUpdate, db: Session = Depends(get_db)):
    return service.change_status(db, item_id, data)


@router.post("/{item_id}/preuve", response_model=ColisResponse)
def upload_proof(
    item_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    return service.upload_proof(db, item_id, file)


@router.delete("/{item_id}", status_code=204, response_class=Response)
def delete(item_id: int, db: Session = Depends(get_db)):
    service.delete(db, item_id)
    return Response(status_code=204)
