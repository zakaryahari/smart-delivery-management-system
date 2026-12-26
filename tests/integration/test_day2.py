API = "/api/v1"


def test_zone_crud(client):
    response = client.post(
        f"{API}/zones", json={"nom": "Safi", "code_postal": "46000"}
    )
    assert response.status_code == 201
    zone_id = response.json()["id"]
    assert client.get(f"{API}/zones/{zone_id}").status_code == 200
    assert len(client.get(f"{API}/zones?offset=0&limit=1").json()) == 1
    response = client.patch(
        f"{API}/zones/{zone_id}", json={"nom": "Safi Centre"}
    )
    assert response.json()["nom"] == "Safi Centre"
    assert client.delete(f"{API}/zones/{zone_id}").status_code == 204
    assert client.get(f"{API}/zones/{zone_id}").status_code == 404


def test_invalid_email(client):
    response = client.post(
        f"{API}/clients",
        json={
            "nom": "Test",
            "prenom": "Ali",
            "email": "invalid",
            "telephone": "0600000000",
            "adresse": "Safi",
        },
    )
    assert response.status_code == 422


def test_driver_requires_existing_zone(client):
    response = client.post(
        f"{API}/livreurs",
        json={
            "nom": "Test",
            "prenom": "Ali",
            "telephone": "0600000000",
            "vehicule": "Moto",
            "id_zone": 999,
        },
    )
    assert response.status_code == 404


def test_referenced_zone_cannot_be_deleted(client):
    zone = client.post(
        f"{API}/zones", json={"nom": "Safi", "code_postal": "46000"}
    ).json()
    response = client.post(
        f"{API}/livreurs",
        json={
            "nom": "Test",
            "prenom": "Ali",
            "telephone": "0600000000",
            "vehicule": "Moto",
            "id_zone": zone["id"],
        },
    )
    assert response.status_code == 201
    assert client.delete(f"{API}/zones/{zone['id']}").status_code == 409
