from typing import Literal

from pydantic import BaseModel, Field


class Filters(BaseModel):
    offset: int = Field(0, ge=0)
    limit: int = Field(20, ge=1, le=100)
    q: str | None = Field(None, max_length=100)
    sort_by: Literal["id", "nom", "prenom", "id_zone"] = "id"
    order: Literal["asc", "desc"] = "asc"
    id_zone: int | None = Field(None, gt=0)
