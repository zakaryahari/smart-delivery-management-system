import pytest

from scripts import seed_users


def test_seed_refuses_production(monkeypatch):
    monkeypatch.setattr(seed_users.settings, "app_env", "production")
    with pytest.raises(SystemExit, match="développement"):
        seed_users.main()
