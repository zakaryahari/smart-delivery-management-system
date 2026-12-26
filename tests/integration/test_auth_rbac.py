from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.core.config import settings
from app.core.security import create_access_token, hash_password
from app.modules.auth.model import Role, Utilisateur
from tests.integration.test_day3 import prepare_parcel

pytestmark = pytest.mark.integration
PASSWORD = "ClientPassword123!"


def register(client, email="client@example.com"):
    return client.post(
        "/auth/register",
        json={
            "nom": "Test",
            "prenom": "Client",
            "email": email,
            "telephone": "0600000000",
            "adresse": "Safi",
            "password": PASSWORD,
        },
    )


def authorize(client, user):
    client.headers["Authorization"] = f"Bearer {create_access_token(user)}"


def test_register_login_me(anonymous_client):
    client = anonymous_client
    response = register(client, "CLIENT@example.com")
    assert response.status_code == 201
    assert response.json()["role"] == "CLIENT_EXPEDITEUR"
    assert "mot_de_passe_hash" not in response.text
    assert register(client).status_code == 409
    assert (
        client.post(
            "/auth/login",
            json={"email": "client@example.com", "password": "wrong"},
        ).status_code
        == 401
    )
    token = client.post(
        "/auth/login",
        json={"email": "CLIENT@example.com", "password": PASSWORD},
    )
    assert token.status_code == 200
    client.headers["Authorization"] = "Bearer " + token.json()["access_token"]
    assert client.get("/auth/me").json()["id"] == response.json()["id"]
    assert client.get("/api/v1/auth/me").status_code == 200
    assert client.get("/api/v1/zones").status_code == 403


@pytest.mark.parametrize("token", [None, "bad", "expired"])
def test_unauthorized(anonymous_client, token):
    if token == "expired":
        token = jwt.encode(
            {
                "sub": "1",
                "role": "GESTIONNAIRE",
                "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
            },
            settings.jwt_secret_key.get_secret_value(),
            algorithm="HS256",
        )
    if token:
        anonymous_client.headers["Authorization"] = "Bearer " + token
    for route in [
        "/auth/me",
        "/api/v1/clients",
        "/api/v1/destinataires",
        "/api/v1/livreurs",
        "/api/v1/zones",
        "/api/v1/colis",
        "/api/v1/colis/1/historique",
        "/api/v1/colis/suivi/test",
    ]:
        assert anonymous_client.get(route).status_code == 401


def test_inactive_and_database_role(client, db):
    user = db.query(Utilisateur).filter_by(email="manager@example.com").one()
    user.actif = False
    db.commit()
    assert client.get("/auth/me").status_code == 401
    assert (
        client.post(
            "/auth/login",
            json={"email": user.email, "password": "ManagerPassword123!"},
        ).status_code
        == 401
    )
    user.actif = True
    profile = register(client).json()
    # Libérer le profil avant de le relier au gestionnaire transformé.
    other = db.get(Utilisateur, profile["id"])
    db.delete(other)
    db.flush()
    user.role = Role.CLIENT_EXPEDITEUR
    user.id_client_expediteur = profile["id_client_expediteur"]
    db.commit()
    assert client.get("/api/v1/zones").status_code == 403


def test_client_isolation_and_sender_impersonation(client, db):
    parcel, _, _, _ = prepare_parcel(client)
    first = register(client, "first@example.com").json()
    second = register(client, "second@example.com").json()
    first_user = db.get(Utilisateur, first["id"])
    authorize(client, first_user)
    payload = {
        key: parcel[key]
        for key in (
            "description",
            "poids",
            "ville_destination",
            "id_zone",
            "id_destinataire",
        )
    }
    payload["id_client_expediteur"] = second["id_client_expediteur"]
    response = client.post("/api/v1/colis", json=payload)
    assert response.status_code == 201
    own = response.json()
    assert own["id_client_expediteur"] == first["id_client_expediteur"]
    rows = client.get(
        "/api/v1/colis",
        params={
            "id_client_expediteur": second["id_client_expediteur"],
            "limit": 1,
        },
    ).json()
    assert [row["id"] for row in rows] == [own["id"]]
    url = f"/api/v1/colis/{own['id']}"
    assert client.get(url + "/historique").status_code == 200
    assert (
        client.patch(url + "/statut", json={"statut": "collecté"}).status_code
        == 403
    )
    assert (
        client.patch(url + "/livreur", json={"id_livreur": 1}).status_code
        == 403
    )
    assert client.delete(url).status_code == 403
    authorize(client, db.get(Utilisateur, second["id"]))
    assert client.get(url).status_code == 403
    assert client.get(url + "/historique").status_code == 403
    assert (
        client.get("/api/v1/colis/suivi/" + own["numero_suivi"]).status_code
        == 403
    )
    assert client.get("/api/v1/colis?q=Livres").json() == []


def test_driver_isolation(client, db, tmp_path, monkeypatch):
    from app.modules.colis import service

    monkeypatch.setattr(service, "PROOF_DIR", tmp_path)
    parcel, driver, wrong_driver, _ = prepare_parcel(client)
    url = f"/api/v1/colis/{parcel['id']}"
    assert (
        client.patch(
            url + "/livreur", json={"id_livreur": driver["id"]}
        ).status_code
        == 200
    )
    users = []
    for index, profile in enumerate([driver, wrong_driver]):
        user = Utilisateur(
            email=f"driver{index}@example.com",
            role=Role.LIVREUR,
            id_livreur=profile["id"],
            mot_de_passe_hash=hash_password(PASSWORD),
        )
        db.add(user)
        db.commit()
        users.append(user)
    authorize(client, users[1])
    assert client.get(url).status_code == 403
    assert client.get(url + "/historique").status_code == 403
    assert (
        client.patch(url + "/statut", json={"statut": "collecté"}).status_code
        == 403
    )
    assert (
        client.post(
            url + "/preuve", files={"file": ("a.pdf", b"%PDF-test")}
        ).status_code
        == 403
    )
    assert client.get(f"/api/v1/colis?id_livreur={driver['id']}").json() == []
    authorize(client, users[0])
    assert client.get(url).status_code == 200
    assert client.get(url + "/historique").status_code == 200
    assert (
        client.patch(
            url + "/livreur", json={"id_livreur": driver["id"]}
        ).status_code
        == 403
    )
    assert client.get("/api/v1/clients").status_code == 403
    for status in ["collecté", "en stock", "en transit"]:
        assert (
            client.patch(url + "/statut", json={"statut": status}).status_code
            == 200
        )
    assert (
        client.patch(url + "/statut", json={"statut": "livré"}).status_code
        == 400
    )
    assert (
        client.post(
            url + "/preuve", files={"file": ("a.pdf", b"%PDF-test")}
        ).status_code
        == 200
    )
    assert (
        client.patch(url + "/statut", json={"statut": "livré"}).status_code
        == 200
    )
    assert len(client.get(url + "/historique").json()) == 5


def test_public_status(client):
    parcel, _, _, _ = prepare_parcel(client)
    history = client.get(f"/api/v1/colis/{parcel['id']}/historique").json()
    client.headers.pop("Authorization")
    response = client.get(f"/public/colis/{parcel['id']}/statut")
    assert response.status_code == 200
    assert set(response.json()) == {
        "statut",
        "derniere_mise_a_jour",
        "ville_destination",
    }
    assert (
        response.json()["derniere_mise_a_jour"]
        == history[-1]["date_changement"]
    )
    assert client.get("/public/colis/999999/statut").status_code == 404
    assert client.get("/docs").status_code == 200
    assert (
        "HTTPBearer"
        in client.get("/openapi.json").json()["components"]["securitySchemes"]
    )


def test_registration_cannot_select_role(anonymous_client):
    payload = {
        "nom": "Test",
        "prenom": "Client",
        "email": "evil@example.com",
        "telephone": "0600000000",
        "adresse": "Safi",
        "password": PASSWORD,
    }
    for extra in [
        {"role": "GESTIONNAIRE"},
        {"id_livreur": 1},
        {"actif": True},
    ]:
        assert (
            anonymous_client.post(
                "/auth/register", json={**payload, **extra}
            ).status_code
            == 422
        )
