from contextlib import contextmanager
from types import SimpleNamespace

from sqlalchemy import func, select

from app.modules.auth.model import Role, Utilisateur
from scripts import seed_users


def test_development_seed_is_idempotent(db, monkeypatch):
    monkeypatch.setattr(seed_users.settings, "app_env", "development")
    for role in Role:
        monkeypatch.setenv(
            f"SEED_{role.value}_EMAIL", f"{role.value.lower()}@example.com"
        )
        monkeypatch.setenv(f"SEED_{role.value}_PASSWORD", "SeedPassword123!")

    @contextmanager
    def test_session():
        with db.begin_nested():
            yield db

    monkeypatch.setattr(
        seed_users, "SessionLocal", SimpleNamespace(begin=test_session)
    )
    seed_users.main()
    seed_users.main()
    assert db.scalar(select(func.count()).select_from(Utilisateur)) == 3
    accounts = db.scalars(select(Utilisateur)).all()
    assert {account.role for account in accounts} == set(Role)
    for account in accounts:
        assert account.mot_de_passe_hash.startswith("$argon2")
        if account.role == Role.LIVREUR:
            assert account.id_livreur is not None
        elif account.role == Role.CLIENT_EXPEDITEUR:
            assert account.id_client_expediteur is not None
