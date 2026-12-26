from app.modules.auth.dependencies import require_roles
from app.modules.auth.model import Role
from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.modules.destinataires.filters import Filters
from app.database.session import get_db
from app.modules.destinataires import service
from app.modules.destinataires.schema import (
    DestinataireCreate,
    DestinataireUpdate,
    DestinataireResponse,
)

router = APIRouter(
    prefix="/api/v1/destinataires",
    dependencies=[Depends(require_roles(Role.GESTIONNAIRE))],
    tags=["Destinataires"],
)


@router.get("", response_model=list[DestinataireResponse])
def get_all(filters: Filters = Depends(), db: Session = Depends(get_db)):
    return service.get_all(db, filters)


@router.get("/{item_id}", response_model=DestinataireResponse)
def get_one(item_id: int, db: Session = Depends(get_db)):
    return service.get_one(db, item_id)


@router.post("", response_model=DestinataireResponse, status_code=201)
def create(data: DestinataireCreate, db: Session = Depends(get_db)):
    return service.create(db, data)


@router.patch("/{item_id}", response_model=DestinataireResponse)
def update(
    item_id: int, data: DestinataireUpdate, db: Session = Depends(get_db)
):
    return service.update(db, item_id, data)


@router.delete("/{item_id}", status_code=204, response_class=Response)
def delete(item_id: int, db: Session = Depends(get_db)):
    service.delete(db, item_id)
    return Response(status_code=204)
