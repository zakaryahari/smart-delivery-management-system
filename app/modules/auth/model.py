from datetime import datetime
from enum import Enum

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    func,
)
from sqlalchemy import Enum as SQLAEnum
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Role(str, Enum):
    GESTIONNAIRE = "GESTIONNAIRE"
    LIVREUR = "LIVREUR"
    CLIENT_EXPEDITEUR = "CLIENT_EXPEDITEUR"


class Utilisateur(Base):
    __tablename__ = "utilisateurs"
    __table_args__ = (
        CheckConstraint(
            "(role = 'GESTIONNAIRE' AND id_livreur IS NULL AND id_client_expediteur IS NULL) OR "
            "(role = 'LIVREUR' AND id_livreur IS NOT NULL AND id_client_expediteur IS NULL) OR "
            "(role = 'CLIENT_EXPEDITEUR' AND id_client_expediteur IS NOT NULL AND id_livreur IS NULL)",
            name="ck_utilisateur_profil",
        ),
        CheckConstraint(
            "email = lower(trim(email))", name="ck_utilisateur_email"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    mot_de_passe_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[Role] = mapped_column(
        SQLAEnum(Role, native_enum=False, create_constraint=True)
    )
    actif: Mapped[bool] = mapped_column(
        Boolean, default=True, server_default="true"
    )
    date_creation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    id_livreur: Mapped[int | None] = mapped_column(
        ForeignKey("livreurs.id"), unique=True
    )
    id_client_expediteur: Mapped[int | None] = mapped_column(
        ForeignKey("clients_expediteurs.id"), unique=True
    )
