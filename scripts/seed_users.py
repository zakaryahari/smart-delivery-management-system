"""Exécuter : python -m scripts.seed_users (développement uniquement)."""

import os

from dotenv import load_dotenv
from pydantic import EmailStr, TypeAdapter
from sqlalchemy import select

from app.core.config import settings
from app.core.security import hash_password
from app.database.session import SessionLocal
from app.modules.auth.model import Role, Utilisateur
from app.modules.auth.repository import get_by_email
from app.modules.clients.model import ClientExpediteur
from app.modules.livreurs.model import Livreur
from app.modules.zones.model import Zone

# Enregistrer les tables référencées dans les métadonnées.
from app.modules.destinataires.model import Destinataire  # noqa: F401
from app.modules.colis.model import Colis  # noqa: F401


def main() -> None:
    if settings.app_env != "development":
        raise SystemExit("Seed autorisé uniquement en développement")
    load_dotenv()
    credentials = []
    for role in Role:
        email = os.environ.get(f"SEED_{role.value}_EMAIL", "").strip().lower()
        password = os.environ.get(f"SEED_{role.value}_PASSWORD", "")
        TypeAdapter(EmailStr).validate_python(email)
        if len(password) < 12:
            raise SystemExit(
                f"SEED_{role.value}_PASSWORD : minimum 12 caractères"
            )
        credentials.append((role, email, password))
    if len({email for _, email, _ in credentials}) != len(Role):
        raise SystemExit("Les trois emails doivent être différents")
    with SessionLocal.begin() as db:
        for role, email, password in credentials:
            existing = get_by_email(db, email)
            if existing:
                if existing.role != role:
                    raise SystemExit("Un email existe déjà avec un autre rôle")
                continue
            user = Utilisateur(
                email=email,
                role=role,
                mot_de_passe_hash=hash_password(password),
            )
            if role == Role.CLIENT_EXPEDITEUR:
                profile = ClientExpediteur(
                    nom="Démo",
                    prenom="Client",
                    email=email,
                    telephone="0600000000",
                    adresse="Safi",
                )
                db.add(profile)
                db.flush()
                user.id_client_expediteur = profile.id
            elif role == Role.LIVREUR:
                zone = db.scalar(select(Zone).where(Zone.nom == "Safi démo"))
                if zone is None:
                    zone = Zone(nom="Safi démo", code_postal="46000")
                    db.add(zone)
                    db.flush()
                profile = Livreur(
                    nom="Démo",
                    prenom="Livreur",
                    telephone="0600000000",
                    vehicule="Moto",
                    id_zone=zone.id,
                )
                db.add(profile)
                db.flush()
                user.id_livreur = profile.id
            db.add(user)
    print(
        "Comptes de développement disponibles (mots de passe inchangés si existants)."
    )


if __name__ == "__main__":
    main()
