from pydantic import BaseModel, Field


class LivreurCreate(BaseModel):
    nom: str = Field(min_length=1, max_length=100)
    prenom: str = Field(min_length=1, max_length=100)
    telephone: str = Field(min_length=1, max_length=20)
    vehicule: str = Field(min_length=1, max_length=100)
    id_zone: int = Field(gt=0)


class LivreurUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=1, max_length=100)
    prenom: str | None = Field(default=None, min_length=1, max_length=100)
    telephone: str | None = Field(default=None, min_length=1, max_length=20)
    vehicule: str | None = Field(default=None, min_length=1, max_length=100)
    id_zone: int | None = Field(default=None, gt=0)


class LivreurResponse(LivreurCreate):
    id: int
