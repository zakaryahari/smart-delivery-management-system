from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.modules.auth import mapper, service
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.model import Utilisateur
from app.modules.auth.schema import (
    Login,
    Register,
    TokenResponse,
    UserResponse,
)

router = APIRouter(prefix="/auth", tags=["Authentification"])


@router.post("/register", response_model=UserResponse, status_code=201)
def register(data: Register, db: Session = Depends(get_db)):
    return service.register(db, data)


@router.post("/login", response_model=TokenResponse)
def login(data: Login, db: Session = Depends(get_db)):
    return service.login(db, data)


@router.get("/me", response_model=UserResponse)
def me(user: Utilisateur = Depends(get_current_user)):
    return mapper.to_response(user)
