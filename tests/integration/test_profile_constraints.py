import pytest
from sqlalchemy.exc import IntegrityError

from app.modules.auth.model import Role, Utilisateur
from tests.integration.test_auth_rbac import register

pytestmark = pytest.mark.integration


@pytest.mark.parametrize("role", [Role.LIVREUR, Role.CLIENT_EXPEDITEUR])
def test_role_requires_profile(db, role):
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.add(
                Utilisateur(
                    email="invalid@example.com",
                    role=role,
                    mot_de_passe_hash="test-hash",
                )
            )
            db.flush()


def test_duplicate_profile_link(anonymous_client, db):
    profile = register(anonymous_client).json()
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.add(
                Utilisateur(
                    email="duplicate@example.com",
                    role=Role.CLIENT_EXPEDITEUR,
                    id_client_expediteur=profile["id_client_expediteur"],
                    mot_de_passe_hash="test-hash",
                )
            )
            db.flush()


def test_manager_cannot_have_profile(anonymous_client, db):
    profile = register(anonymous_client).json()
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.add(
                Utilisateur(
                    email="invalid-manager@example.com",
                    role=Role.GESTIONNAIRE,
                    id_client_expediteur=profile["id_client_expediteur"],
                    mot_de_passe_hash="test-hash",
                )
            )
            db.flush()
