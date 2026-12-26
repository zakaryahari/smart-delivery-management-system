from datetime import datetime, timezone
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest
from fastapi import UploadFile

from app.core.exceptions import BusinessError, ForbiddenError, NotFoundError
from app.modules.auth.model import Role
from app.modules.colis import service, mapper
from app.modules.colis.filters import Filters
from app.modules.colis.schema import Affectation, ColisCreate, StatutUpdate


@pytest.fixture
def parcel():
    return SimpleNamespace(
        id=1,
        numero_suivi="SDMS-TEST",
        description="Livres",
        poids=2,
        statut="créé",
        priorite="normale",
        ville_destination="Safi",
        id_livreur=2,
        id_client_expediteur=3,
        id_destinataire=4,
        id_zone=5,
        chemin_preuve_livraison=None,
        date_creation=datetime.now(timezone.utc),
    )


@pytest.fixture
def manager():
    return SimpleNamespace(
        role=Role.GESTIONNAIRE, id_livreur=None, id_client_expediteur=None
    )


def test_creation_history(parcel, manager):
    data = ColisCreate(
        description="Livres",
        poids=2,
        ville_destination="Safi",
        id_client_expediteur=3,
        id_destinataire=4,
        id_zone=5,
    )
    db = Mock()
    with patch.object(service, "check_references"), patch.object(
        service.repository, "create", return_value=parcel
    ), patch.object(service.historique_repository, "create") as history:
        assert service.create(db, data, manager).id == 1
    history.assert_called_once_with(db, 1, "créé", "Demande créée")
    db.commit.assert_called_once()


@pytest.mark.parametrize(
    "current,target,valid",
    [
        ("créé", "collecté", True),
        ("créé", "livré", False),
        ("collecté", "créé", False),
        ("livré", "livré", False),
    ],
)
def test_transitions(parcel, manager, current, target, valid):
    parcel.statut = current
    with patch.object(
        service.repository, "get_by_id", return_value=parcel
    ), patch.object(service.repository, "update"), patch.object(
        service.historique_repository, "create"
    ) as history:
        if valid:
            service.change_status(
                Mock(), 1, StatutUpdate(statut=target), manager
            )
            history.assert_called_once()
        else:
            with pytest.raises(BusinessError):
                service.change_status(
                    Mock(), 1, StatutUpdate(statut=target), manager
                )
            history.assert_not_called()


@pytest.mark.parametrize("zone", [5, 99, None])
def test_assignment(parcel, zone):
    driver = SimpleNamespace(id=2, id_zone=zone) if zone else None
    with patch.object(
        service.repository, "get_by_id", return_value=parcel
    ), patch.object(
        service.livreur_repository, "get_by_id", return_value=driver
    ), patch.object(
        service.repository, "update"
    ):
        if zone == 5:
            service.assign_driver(Mock(), 1, Affectation(id_livreur=2))
        else:
            with pytest.raises(BusinessError):
                service.assign_driver(Mock(), 1, Affectation(id_livreur=2))


def test_delivery_proof(parcel, manager, tmp_path, monkeypatch):
    parcel.statut = "en transit"
    monkeypatch.setattr(service, "PROOF_DIR", tmp_path)

    def update(db, obj, changes):
        for key, value in changes.items():
            setattr(obj, key, value)

    with patch.object(
        service.repository, "get_by_id", return_value=parcel
    ), patch.object(
        service.repository, "update", side_effect=update
    ), patch.object(
        service.historique_repository, "create"
    ):
        with pytest.raises(BusinessError):
            service.change_status(
                Mock(), 1, StatutUpdate(statut="livré"), manager
            )
        file = UploadFile(
            filename="proof.pdf", file=BytesIO(b"%PDF-1.4\n%%EOF")
        )
        assert service.upload_proof(Mock(), 1, file, manager).preuve_livraison
        assert (
            service.change_status(
                Mock(), 1, StatutUpdate(statut="livré"), manager
            ).statut
            == "livré"
        )


@pytest.mark.parametrize(
    "role,profile,allowed",
    [
        (Role.LIVREUR, 2, True),
        (Role.LIVREUR, 9, False),
        (Role.CLIENT_EXPEDITEUR, 3, True),
        (Role.CLIENT_EXPEDITEUR, 9, False),
    ],
)
def test_ownership(parcel, role, profile, allowed):
    account = SimpleNamespace(
        role=role, id_livreur=profile, id_client_expediteur=profile
    )
    if allowed:
        service.check_ownership(parcel, account)
    else:
        with pytest.raises(ForbiddenError):
            service.check_ownership(parcel, account)


def test_scoped_query_and_mapper(parcel):
    account = SimpleNamespace(
        role=Role.CLIENT_EXPEDITEUR, id_client_expediteur=3
    )
    with patch.object(
        service.repository, "get_all", return_value=[parcel]
    ) as query:
        result = service.get_all(
            Mock(), Filters(id_client_expediteur=99, offset=20), account
        )
    assert query.call_args.args[1].id_client_expediteur == 3
    assert query.call_args.args[1].offset == 20
    assert result == [mapper.to_response(parcel)]


def test_missing_parcel():
    with patch.object(service.repository, "get_by_id", return_value=None):
        with pytest.raises(NotFoundError):
            service.get_or_404(Mock(), 99)


def test_update_business_rules(parcel):
    from app.modules.colis.schema import ColisUpdate

    with patch.object(
        service.repository, "get_by_id", return_value=parcel
    ), patch.object(service, "check_references"), patch.object(
        service.repository, "update"
    ), patch.object(
        service.livreur_repository,
        "get_by_id",
        return_value=SimpleNamespace(id_zone=5),
    ):
        assert (
            service.update(Mock(), 1, ColisUpdate(description="Nouveau")).id
            == 1
        )
        with pytest.raises(BusinessError):
            service.update(Mock(), 1, ColisUpdate(description=None))
        with pytest.raises(BusinessError):
            service.update(Mock(), 1, ColisUpdate(id_zone=99))
        parcel.statut = "livré"
        with pytest.raises(BusinessError):
            service.update(Mock(), 1, ColisUpdate(description="Nouveau"))
        with pytest.raises(BusinessError):
            service.assign_driver(Mock(), 1, Affectation(id_livreur=2))


@pytest.mark.parametrize(
    "filename,content",
    [("a.exe", b"invalid"), ("a.pdf", b""), ("a.pdf", b"wrong signature")],
)
def test_invalid_proof(parcel, manager, filename, content):
    parcel.statut = "en transit"
    with patch.object(service.repository, "get_by_id", return_value=parcel):
        with pytest.raises(BusinessError):
            service.upload_proof(
                Mock(),
                1,
                UploadFile(filename=filename, file=BytesIO(content)),
                manager,
            )


def test_proof_write_rollback(parcel, manager, tmp_path, monkeypatch):
    parcel.statut = "en transit"
    monkeypatch.setattr(service, "PROOF_DIR", tmp_path)
    db = Mock()
    db.commit.side_effect = RuntimeError("database failure")
    with patch.object(
        service.repository, "get_by_id", return_value=parcel
    ), patch.object(service.repository, "update"):
        with pytest.raises(RuntimeError):
            service.upload_proof(
                db,
                1,
                UploadFile(filename="a.pdf", file=BytesIO(b"%PDF-test")),
                manager,
            )
    db.rollback.assert_called_once()
    assert list(tmp_path.iterdir()) == []
