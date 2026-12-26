from importlib import import_module
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from app.core.exceptions import BusinessError, NotFoundError


@pytest.mark.parametrize(
    "module", ["clients", "destinataires", "zones", "livreurs"]
)
def test_crud_services(module):
    service = import_module(f"app.modules.{module}.service")
    obj = SimpleNamespace(id=1, id_zone=2)
    data = Mock()
    data.id_zone = 2
    data.model_dump.return_value = {"nom": "Safi"}
    db = Mock()
    with patch.object(
        service.repository, "get_by_id", return_value=obj
    ), patch.object(
        service.repository, "get_all", return_value=[obj]
    ), patch.object(
        service.repository, "create", return_value=obj
    ), patch.object(
        service.repository, "update"
    ) as update, patch.object(
        service.repository, "delete"
    ) as delete, patch.object(
        service.mapper, "to_response", return_value="mapped"
    ):
        assert service.get_one(db, 1) == "mapped"
        assert service.get_all(db, Mock()) == ["mapped"]
        if module == "livreurs":
            with patch.object(
                service.zone_repository, "get_by_id", return_value=obj
            ):
                assert service.create(db, data) == "mapped"
        else:
            assert service.create(db, data) == "mapped"
        assert service.update(db, 1, data) == "mapped"
        update.assert_called_once_with(db, obj, {"nom": "Safi"})
        service.delete(db, 1)
        delete.assert_called_once_with(db, obj)
        data.model_dump.return_value = {"nom": None}
        with pytest.raises(BusinessError):
            service.update(db, 1, data)
    with patch.object(service.repository, "get_by_id", return_value=None):
        with pytest.raises(NotFoundError):
            service.get_one(db, 99)


def test_driver_zone_change():
    from app.modules.livreurs import service

    obj = SimpleNamespace(id=1, id_zone=2)
    data = Mock()
    data.model_dump.return_value = {"id_zone": 3}
    with patch.object(
        service.repository, "get_by_id", return_value=obj
    ), patch.object(service.zone_repository, "get_by_id", return_value=None):
        with pytest.raises(NotFoundError):
            service.update(Mock(), 1, data)
    with patch.object(
        service.repository, "get_by_id", return_value=obj
    ), patch.object(
        service.zone_repository, "get_by_id", return_value=obj
    ), patch.object(
        service.colis_repository,
        "has_incompatible_assignment",
        return_value=False,
    ), patch.object(
        service.repository, "update"
    ), patch.object(
        service.mapper, "to_response", return_value="mapped"
    ):
        assert service.update(Mock(), 1, data) == "mapped"
