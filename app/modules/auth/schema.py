from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.modules.auth.model import Role
from app.modules.clients.schema import ClientExpediteurCreate


class Register(ClientExpediteurCreate):
    model_config = ConfigDict(extra="forbid")
    password: str = Field(min_length=12, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class Login(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class UserResponse(BaseModel):
    id: int
    email: str
    role: Role
    actif: bool
    id_livreur: int | None
    id_client_expediteur: int | None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
