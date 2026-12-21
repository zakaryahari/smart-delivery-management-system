from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class HistoriqueResponse(BaseModel):
    id: int
    id_colis: int
    statut: Literal["créé", "collecté", "en stock", "en transit", "livré"]
    date_changement: datetime
    commentaire: str | None
