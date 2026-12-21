from typing import Literal

from pydantic import BaseModel, Field

from app.modules.colis.schema import Priorite, Statut


class Filters(BaseModel):
    offset: int = Field(0, ge=0)
    limit: int = Field(20, ge=1, le=100)
    q: str | None = Field(None, max_length=100)
    sort_by: Literal["id", "date_creation", "poids", "priorite", "statut", "ville_destination", "id_zone"] = "id"
    order: Literal["asc", "desc"] = "asc"
    statut: Statut | None = None
    priorite: Priorite | None = None
    id_zone: int | None = Field(None, gt=0)
    id_client_expediteur: int | None = Field(None, gt=0)
    id_livreur: int | None = Field(None, gt=0)
    ville: str | None = Field(None, max_length=100)
