from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.modules.clients import service
from app.modules.clients.schema import ClientExpediteurCreate, ClientExpediteurUpdate, ClientExpediteurResponse

router = APIRouter(prefix="/api/v1/clients", tags=["Clients"])


@router.get("", response_model=list[ClientExpediteurResponse])
def get_all(
    offset: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return service.get_all(db, offset, limit)


@router.get("/{item_id}", response_model=ClientExpediteurResponse)
def get_one(item_id: int, db: Session = Depends(get_db)):
    return service.get_one(db, item_id)


@router.post("", response_model=ClientExpediteurResponse, status_code=201)
def create(data: ClientExpediteurCreate, db: Session = Depends(get_db)):
    return service.create(db, data)


@router.patch("/{item_id}", response_model=ClientExpediteurResponse)
def update(item_id: int, data: ClientExpediteurUpdate, db: Session = Depends(get_db)):
    return service.update(db, item_id, data)


@router.delete("/{item_id}", status_code=204, response_class=Response)
def delete(item_id: int, db: Session = Depends(get_db)):
    service.delete(db, item_id)
    return Response(status_code=204)
