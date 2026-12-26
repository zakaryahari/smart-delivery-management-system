from app.modules.auth.dependencies import require_roles
from app.modules.auth.model import Role
from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.modules.zones.filters import Filters
from app.database.session import get_db
from app.modules.zones import service
from app.modules.zones.schema import ZoneCreate, ZoneUpdate, ZoneResponse

router = APIRouter(
    prefix="/api/v1/zones",
    dependencies=[Depends(require_roles(Role.GESTIONNAIRE))],
    tags=["Zones"],
)


@router.get("", response_model=list[ZoneResponse])
def get_all(filters: Filters = Depends(), db: Session = Depends(get_db)):
    return service.get_all(db, filters)


@router.get("/{item_id}", response_model=ZoneResponse)
def get_one(item_id: int, db: Session = Depends(get_db)):
    return service.get_one(db, item_id)


@router.post("", response_model=ZoneResponse, status_code=201)
def create(data: ZoneCreate, db: Session = Depends(get_db)):
    return service.create(db, data)


@router.patch("/{item_id}", response_model=ZoneResponse)
def update(item_id: int, data: ZoneUpdate, db: Session = Depends(get_db)):
    return service.update(db, item_id, data)


@router.delete("/{item_id}", status_code=204, response_class=Response)
def delete(item_id: int, db: Session = Depends(get_db)):
    service.delete(db, item_id)
    return Response(status_code=204)
