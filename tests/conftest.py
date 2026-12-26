import os
import secrets
import tempfile
from pathlib import Path

os.environ["JWT_SECRET_KEY"] = secrets.token_urlsafe(48)

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.main import app
from app.modules.auth.model import Role, Utilisateur
from app.core.security import create_access_token, hash_password


def pytest_configure(config: pytest.Config) -> None:
    if os.name != "nt" or config.option.basetemp is not None:
        return
    # Éviter le dossier Temp Windows partagé, parfois inaccessible.
    root = Path(config.rootpath) / ".pytest_tmp"
    root.mkdir(exist_ok=True)
    temporary = tempfile.TemporaryDirectory(prefix="windows-", dir=root)
    config.add_cleanup(temporary.cleanup)
    # Un dossier par exécution : aucun fichier d'une autre session n'est effacé.
    config.option.basetemp = str(Path(temporary.name) / "tests")


def validate_test_url(value: str) -> str:
    url = make_url(value)
    # Liste fermée : aucun nom ou compte de développement n'est accepté.
    if (
        url.get_backend_name() != "postgresql"
        or url.database != "sdms_test_db"
        or url.username != "sdms_test_user"
        or url.host not in {"localhost", "127.0.0.1", "db_test"}
        or url.port != (5432 if url.host == "db_test" else 5433)
    ):
        raise RuntimeError("Base de test non autorisée")
    return value


@pytest.fixture(scope="session")
def test_engine():
    value = os.environ.get("TEST_DATABASE_URL")
    if not value:
        pytest.fail("TEST_DATABASE_URL requis : PostgreSQL de test uniquement")
    value = validate_test_url(value)
    engine = create_engine(value)
    from app.core.config import settings

    if make_url(settings.database_url).database == make_url(value).database:
        raise RuntimeError(
            "La base de développement ne peut pas servir aux tests"
        )
    previous = settings.database_url
    settings.database_url = value
    try:
        command.upgrade(Config("alembic.ini"), "head")
        command.downgrade(Config("alembic.ini"), "bf6635479e35")
        command.upgrade(Config("alembic.ini"), "head")
    finally:
        settings.database_url = previous
    yield engine
    engine.dispose()


@pytest.fixture
def db(test_engine):
    connection = test_engine.connect()
    transaction = connection.begin()
    session = Session(
        bind=connection, join_transaction_mode="create_savepoint"
    )
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def anonymous_client(db):
    def override_db():
        yield db

    app.dependency_overrides[get_db] = override_db
    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def client(anonymous_client, db):
    # Les scénarios Part 1 utilisent maintenant un vrai JWT gestionnaire.
    user = Utilisateur(
        email="manager@example.com",
        role=Role.GESTIONNAIRE,
        mot_de_passe_hash=hash_password("ManagerPassword123!"),
    )
    db.add(user)
    db.commit()
    anonymous_client.headers["Authorization"] = (
        f"Bearer {create_access_token(user)}"
    )
    yield anonymous_client
