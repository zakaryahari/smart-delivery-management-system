import pytest

from tests.conftest import validate_test_url


@pytest.mark.parametrize(
    "url",
    [
        "sqlite:///test.db",
        "postgresql://sdms_user:password@localhost:5433/sdms_db",
        "postgresql://sdms_test_user:password@localhost:5432/sdms_test_db",
        "postgresql://sdms_test_user:password@remote:5433/sdms_test_db",
        "postgresql://sdms_user:password@localhost:5433/sdms_test_db",
    ],
)
def test_reject_unsafe_database(url):
    with pytest.raises(RuntimeError):
        validate_test_url(url)
