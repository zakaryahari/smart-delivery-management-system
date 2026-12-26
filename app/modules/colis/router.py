from app.modules.auth.dependencies import get_current_user, require_roles
from app.modules.auth.model import Role, Utilisateur
from fastapi import APIRouter, Depends, File, Response, UploadFile
from sqlalchemy.orm import Session

from app.modules.colis.filters import Filters
from app.database.session import get_db
from app.modules.colis import service
from app.modules.colis.schema import (
    ColisCreate,
    ColisUpdate,
    ColisResponse,
    Affectation,
    StatutUpdate,
    SuiviResponse,
)

router = APIRouter(prefix="/api/v1/colis", tags=["Colis"])


@router.get("", response_model=list[ColisResponse])
def get_all(
    filters: Filters = Depends(),
    db: Session = Depends(get_db),
    user: Utilisateur = Depends(get_current_user),
):
    return service.get_all(db, filters, user)


@router.get("/suivi/{numero_suivi}", response_model=SuiviResponse)
def get_tracking(
    numero_suivi: str,
    db: Session = Depends(get_db),
    user: Utilisateur = Depends(get_current_user),
):
    return service.get_tracking(db, numero_suivi, user)


@router.get("/{item_id}", response_model=ColisResponse)
def get_one(
    item_id: int,
    db: Session = Depends(get_db),
    user: Utilisateur = Depends(get_current_user),
):
    return service.get_one(db, item_id, user)


@router.post(
    "",
    dependencies=[
        Depends(require_roles(Role.GESTIONNAIRE, Role.CLIENT_EXPEDITEUR))
    ],
    response_model=ColisResponse,
    status_code=201,
)
def create(
    data: ColisCreate,
    db: Session = Depends(get_db),
    user: Utilisateur = Depends(get_current_user),
):
    return service.create(db, data, user)


@router.patch(
    "/{item_id}",
    dependencies=[Depends(require_roles(Role.GESTIONNAIRE))],
    response_model=ColisResponse,
)
def update(
    item_id: int,
    data: ColisUpdate,
    db: Session = Depends(get_db),
    user: Utilisateur = Depends(get_current_user),
):
    return service.update(db, item_id, data)


@router.patch(
    "/{item_id}/livreur",
    dependencies=[Depends(require_roles(Role.GESTIONNAIRE))],
    response_model=ColisResponse,
)
def assign_driver(
    item_id: int,
    data: Affectation,
    db: Session = Depends(get_db),
    user: Utilisateur = Depends(get_current_user),
):
    return service.assign_driver(db, item_id, data)


@router.patch(
    "/{item_id}/statut",
    dependencies=[Depends(require_roles(Role.GESTIONNAIRE, Role.LIVREUR))],
    response_model=ColisResponse,
)
def change_status(
    item_id: int,
    data: StatutUpdate,
    db: Session = Depends(get_db),
    user: Utilisateur = Depends(get_current_user),
):
    return service.change_status(db, item_id, data, user)


@router.post(
    "/{item_id}/preuve",
    dependencies=[Depends(require_roles(Role.GESTIONNAIRE, Role.LIVREUR))],
    response_model=ColisResponse,
)
def upload_proof(
    item_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: Utilisateur = Depends(get_current_user),
):
    return service.upload_proof(db, item_id, file, user)


@router.delete(
    "/{item_id}",
    dependencies=[Depends(require_roles(Role.GESTIONNAIRE))],
    status_code=204,
    response_class=Response,
)
def delete(
    item_id: int,
    db: Session = Depends(get_db),
    user: Utilisateur = Depends(get_current_user),
):
    service.delete(db, item_id)
    return Response(status_code=204)
