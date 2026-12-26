from datetime import datetime, timezone
from importlib import import_module
from types import SimpleNamespace

import pytest

from app.modules.colis.mapper import to_public_statut


@pytest.mark.parametrize(
    "module", ["clients", "destinataires", "livreurs", "zones", "historique"]
)
def test_explicit_mappers(module):
    data = dict(
        id=1,
        nom="Safi",
        prenom="Ali",
        email="ali@example.com",
        telephone="0600000000",
        adresse="Safi",
        vehicule="Moto",
        id_zone=2,
        code_postal="46000",
        id_colis=3,
        statut="créé",
        commentaire=None,
        date_changement=datetime.now(timezone.utc),
        secret="never return",
    )
    obj = SimpleNamespace(**data)
    mapper = import_module(f"app.modules.{module}.mapper")
    response = mapper.to_response(obj).model_dump()
    assert "secret" not in response
    assert response["id"] == 1
    for key, value in response.items():
        assert value == data[key]


def test_public_mapper_latest_history():
    first = datetime(2026, 12, 24, tzinfo=timezone.utc)
    latest = datetime(2026, 12, 25, tzinfo=timezone.utc)
    parcel = SimpleNamespace(
        statut="en transit",
        ville_destination="Safi",
        date_creation=first,
        adresse="private",
        chemin_preuve_livraison="private",
    )
    history = [
        SimpleNamespace(date_changement=first),
        SimpleNamespace(date_changement=latest),
    ]
    response = to_public_statut(parcel, history)
    assert response.derniere_mise_a_jour == latest
    assert set(response.model_dump()) == {
        "statut",
        "derniere_mise_a_jour",
        "ville_destination",
    }
    assert to_public_statut(parcel, []).derniere_mise_a_jour == first
