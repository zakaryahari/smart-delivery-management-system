from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import ConflictError, UnauthorizedError
from app.modules.auth import mapper, service
from app.modules.auth.model import Role
from app.modules.auth.schema import Login, Register


def user():
    return SimpleNamespace(
        id=1,
        email="test@example.com",
        role=Role.CLIENT_EXPEDITEUR,
        actif=True,
        id_client_expediteur=4,
        id_livreur=None,
        mot_de_passe_hash="hash",
    )


def registration():
    return Register(
        nom="Ali",
        prenom="Test",
        email="TEST@example.com",
        telephone="0600000000",
        adresse="Safi",
        password="Password123456!",
    )


def test_register_and_mapper():
    db = Mock()
    with patch.object(
        service.repository, "get_by_email", return_value=None
    ), patch.object(
        service.client_repository, "create", return_value=SimpleNamespace(id=4)
    ), patch.object(
        service.repository, "create", return_value=user()
    ) as create, patch.object(
        service, "hash_password", return_value="hashed"
    ):
        response = service.register(db, registration())
    assert response.email == "test@example.com"
    assert "mot_de_passe_hash" not in mapper.to_response(user()).model_dump()
    assert create.call_args.args[1]["role"] == Role.CLIENT_EXPEDITEUR
    db.commit.assert_called_once()


def test_duplicate():
    with patch.object(service.repository, "get_by_email", return_value=user()):
        with pytest.raises(ConflictError):
            service.register(Mock(), registration())


@pytest.mark.parametrize(
    "error",
    [IntegrityError("insert", {}, Exception()), RuntimeError("failure")],
)
def test_register_rollback(error):
    db = Mock()
    with patch.object(
        service.repository, "get_by_email", return_value=None
    ), patch.object(service.client_repository, "create", side_effect=error):
        with pytest.raises((ConflictError, RuntimeError)):
            service.register(db, registration())
    db.rollback.assert_called_once()


@pytest.mark.parametrize("state", ["ok", "missing", "wrong", "inactive"])
def test_login(state):
    account = user()
    account.actif = state != "inactive"
    with patch.object(
        service.repository,
        "get_by_email",
        return_value=None if state == "missing" else account,
    ), patch.object(
        service, "verify_password", return_value=state != "wrong"
    ), patch.object(
        service, "create_access_token", return_value="token"
    ):
        data = Login(email="test@example.com", password="password")
        if state == "ok":
            assert service.login(Mock(), data).access_token == "token"
        else:
            with pytest.raises(UnauthorizedError):
                service.login(Mock(), data)
