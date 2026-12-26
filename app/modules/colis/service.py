import logging
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.modules.colis.filters import Filters
from app.modules.colis.model import Colis
from app.core.exceptions import BusinessError, NotFoundError, ConflictError
from app.modules.clients import repository as client_repository
from app.modules.destinataires import repository as destinataire_repository
from app.modules.zones import repository as zone_repository
from app.modules.livreurs import repository as livreur_repository
from app.modules.historique import repository as historique_repository
from app.modules.colis import repository, mapper
from app.modules.colis.schema import (
    ColisCreate,
    ColisUpdate,
    Affectation,
    StatutUpdate,
)
from app.modules.auth.model import Role, Utilisateur
from app.core.exceptions import ForbiddenError

logger = logging.getLogger(__name__)
PROOF_DIR = Path("uploads/proofs")
MAX_PROOF_SIZE = 5 * 1024 * 1024
STATUTS = ["créé", "collecté", "en stock", "en transit", "livré"]


def get_or_404(db: Session, item_id: int):
    obj = repository.get_by_id(db, item_id)
    if obj is None:
        raise NotFoundError("Colis introuvable")
    return obj


def check_references(db: Session, data: dict):
    if "id_client_expediteur" in data:
        if (
            client_repository.get_by_id(db, data["id_client_expediteur"])
            is None
        ):
            raise NotFoundError("Client introuvable")
    if "id_destinataire" in data:
        if (
            destinataire_repository.get_by_id(db, data["id_destinataire"])
            is None
        ):
            raise NotFoundError("Destinataire introuvable")
    if "id_zone" in data:
        if zone_repository.get_by_id(db, data["id_zone"]) is None:
            raise NotFoundError("Zone introuvable")


def check_ownership(obj: Colis, user: Utilisateur) -> None:
    if user.role == Role.GESTIONNAIRE:
        return
    if user.role == Role.LIVREUR and user.id_livreur is not None:
        if obj.id_livreur == user.id_livreur:
            return
    if (
        user.role == Role.CLIENT_EXPEDITEUR
        and user.id_client_expediteur is not None
    ):
        if obj.id_client_expediteur == user.id_client_expediteur:
            return
    raise ForbiddenError("Ce colis ne vous appartient pas")


def get_all(db: Session, filters: Filters, user: Utilisateur):
    filters = filters.model_copy()
    # Écraser les filtres d'identité avant la requête et la pagination.
    if user.role == Role.LIVREUR:
        filters.id_livreur = user.id_livreur
    elif user.role == Role.CLIENT_EXPEDITEUR:
        filters.id_client_expediteur = user.id_client_expediteur
    rows = repository.get_all(db, filters)
    return [mapper.to_response(row) for row in rows]


def get_one(db: Session, item_id: int, user: Utilisateur):
    obj = get_or_404(db, item_id)
    check_ownership(obj, user)
    return mapper.to_response(obj)


def get_tracking(db: Session, numero_suivi: str, user: Utilisateur):
    obj = repository.get_by_tracking(db, numero_suivi)
    if obj is None:
        raise NotFoundError("Numéro de suivi introuvable")
    check_ownership(obj, user)
    historique = historique_repository.get_by_colis(db, obj.id)
    return mapper.to_suivi(obj, historique)


def get_public_statut(db: Session, item_id: int):
    obj = get_or_404(db, item_id)
    history = historique_repository.get_by_colis(db, item_id)
    return mapper.to_public_statut(obj, history)


def create(db: Session, data: ColisCreate, user: Utilisateur):
    changes = data.model_dump()
    if user.role == Role.CLIENT_EXPEDITEUR:
        changes["id_client_expediteur"] = user.id_client_expediteur
    elif user.role != Role.GESTIONNAIRE:
        raise ForbiddenError("Création interdite")
    if changes["id_client_expediteur"] is None:
        raise BusinessError("Le client expéditeur est obligatoire")
    check_references(db, changes)
    changes["numero_suivi"] = "SDMS-" + uuid4().hex.upper()
    changes["statut"] = "créé"
    obj = repository.create(db, changes)
    historique_repository.create(db, obj.id, "créé", "Demande créée")
    # One commit: the parcel and its history are saved together.
    db.commit()
    db.refresh(obj)
    logger.info("Création colis id=%s", obj.id)
    return mapper.to_response(obj)


def update(db: Session, item_id: int, data: ColisUpdate):
    obj = get_or_404(db, item_id)
    if obj.statut == "livré":
        raise ConflictError("Un colis livré ne peut plus être modifié")
    changes = data.model_dump(exclude_unset=True)
    if any(value is None for value in changes.values()):
        raise BusinessError("Les champs modifiés ne peuvent pas être null")
    check_references(db, changes)
    if "id_zone" in changes and obj.id_livreur is not None:
        livreur = livreur_repository.get_by_id(db, obj.id_livreur)
        if livreur.id_zone != changes["id_zone"]:
            raise BusinessError(
                "La nouvelle zone doit correspondre à celle du livreur"
            )
    repository.update(db, obj, changes)
    db.commit()
    db.refresh(obj)
    return mapper.to_response(obj)


def assign_driver(db: Session, item_id: int, data: Affectation):
    obj = get_or_404(db, item_id)
    if obj.statut == "livré":
        raise ConflictError("Un colis livré ne peut plus être affecté")
    livreur = livreur_repository.get_by_id(db, data.id_livreur)
    if livreur is None:
        raise NotFoundError("Livreur introuvable")
    if livreur.id_zone != obj.id_zone:
        raise BusinessError("Le livreur doit appartenir à la zone du colis")
    repository.update(db, obj, {"id_livreur": livreur.id})
    db.commit()
    db.refresh(obj)
    logger.info("Affectation colis id=%s livreur id=%s", obj.id, livreur.id)
    return mapper.to_response(obj)


def change_status(
    db: Session, item_id: int, data: StatutUpdate, user: Utilisateur
):
    obj = get_or_404(db, item_id)
    check_ownership(obj, user)
    if user.role == Role.CLIENT_EXPEDITEUR:
        raise ForbiddenError("Modification de statut interdite")
    current_index = STATUTS.index(obj.statut)
    next_index = STATUTS.index(data.statut)
    if next_index != current_index + 1:
        raise BusinessError("Transition de statut invalide")
    if obj.id_livreur is None:
        raise BusinessError("Le colis doit être affecté à un livreur")
    if data.statut == "livré":
        if (
            not obj.chemin_preuve_livraison
            or not Path(obj.chemin_preuve_livraison).is_file()
        ):
            raise BusinessError("Une preuve de livraison est obligatoire")
    repository.update(db, obj, {"statut": data.statut})
    historique_repository.create(db, obj.id, data.statut, data.commentaire)
    db.commit()
    db.refresh(obj)
    logger.info("Statut colis id=%s statut=%s", obj.id, obj.statut)
    return mapper.to_response(obj)


def upload_proof(
    db: Session, item_id: int, file: UploadFile, user: Utilisateur
):
    obj = get_or_404(db, item_id)
    check_ownership(obj, user)
    if user.role == Role.CLIENT_EXPEDITEUR:
        raise ForbiddenError("Ajout de preuve interdit")
    if obj.statut != "en transit":
        raise ConflictError(
            "La preuve est ajoutée lorsque le colis est en transit"
        )
    if obj.chemin_preuve_livraison:
        raise ConflictError("Une preuve existe déjà pour ce colis")
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in (".pdf", ".jpg", ".jpeg", ".png"):
        raise BusinessError("Formats autorisés : PDF, JPG et PNG")
    content = file.file.read(MAX_PROOF_SIZE + 1)
    if not content or len(content) > MAX_PROOF_SIZE:
        raise BusinessError("Fichier vide ou taille supérieure à 5 Mo")
    signatures = {
        ".pdf": b"%PDF-",
        ".jpg": b"\xff\xd8\xff",
        ".jpeg": b"\xff\xd8\xff",
        ".png": b"\x89PNG\r\n\x1a\n",
    }
    if not content.startswith(signatures[suffix]):
        raise BusinessError(
            "Le contenu du fichier ne correspond pas au format"
        )
    PROOF_DIR.mkdir(parents=True, exist_ok=True)
    path = PROOF_DIR / f"{uuid4().hex}{suffix}"
    try:
        path.write_bytes(content)
        repository.update(
            db, obj, {"chemin_preuve_livraison": path.as_posix()}
        )
        db.commit()
    except Exception:
        db.rollback()
        path.unlink(missing_ok=True)
        raise
    db.refresh(obj)
    logger.info("Preuve ajoutée colis id=%s", obj.id)
    return mapper.to_response(obj)


def delete(db: Session, item_id: int):
    obj = get_or_404(db, item_id)
    if obj.statut != "créé" or obj.id_livreur is not None:
        raise ConflictError(
            "Seule une demande créée et non affectée peut être supprimée"
        )
    historique_repository.delete_by_colis(db, obj.id)
    repository.delete(db, obj)
    db.commit()
    logger.info("Suppression demande colis id=%s", item_id)
