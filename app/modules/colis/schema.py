from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

Statut = Literal["créé", "collecté", "en stock", "en transit", "livré"]
Priorite = Literal["basse", "normale", "haute"]


class ColisCreate(BaseModel):
    description: str = Field(min_length=1, max_length=255)
    poids: float = Field(gt=0, allow_inf_nan=False)
    priorite: Priorite = "normale"
    ville_destination: str = Field(min_length=1, max_length=100)
    id_client_expediteur: int | None = Field(default=None, gt=0)
    id_destinataire: int = Field(gt=0)
    id_zone: int = Field(gt=0)


class ColisUpdate(BaseModel):
    description: str | None = Field(default=None, min_length=1, max_length=255)
    poids: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    priorite: Priorite | None = None
    ville_destination: str | None = Field(
        default=None, min_length=1, max_length=100
    )
    id_client_expediteur: int | None = Field(default=None, gt=0)
    id_destinataire: int | None = Field(default=None, gt=0)
    id_zone: int | None = Field(default=None, gt=0)


class Affectation(BaseModel):
    id_livreur: int = Field(gt=0)


class StatutUpdate(BaseModel):
    statut: Statut
    commentaire: str | None = Field(default=None, max_length=255)


class ColisResponse(ColisCreate):
    id: int
    id_client_expediteur: int
    numero_suivi: str
    statut: Statut
    id_livreur: int | None
    preuve_livraison: bool
    date_creation: datetime


class EtapeSuivi(BaseModel):
    statut: Statut
    date_changement: datetime


class SuiviResponse(BaseModel):
    numero_suivi: str
    statut: Statut
    ville_destination: str
    historique: list[EtapeSuivi]


class PublicStatut(BaseModel):
    statut: Statut
    derniere_mise_a_jour: datetime
    ville_destination: str
