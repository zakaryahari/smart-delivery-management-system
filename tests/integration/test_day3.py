from app.modules.colis import service

API = "/api/v1"


def create(client, module, data):
    response = client.post(f"{API}/{module}", json=data)
    assert response.status_code == 201, response.text
    return response.json()


def prepare_parcel(client):
    zone = create(client, "zones", {"nom": "Safi", "code_postal": "46000"})
    other_zone = create(
        client, "zones", {"nom": "Rabat", "code_postal": "10000"}
    )
    person = {
        "nom": "Test",
        "prenom": "Ali",
        "email": "ali@example.com",
        "telephone": "0600000000",
        "adresse": "Safi",
    }
    sender = create(client, "clients", person)
    recipient = create(client, "destinataires", person)
    driver_data = {
        "nom": "Test",
        "prenom": "Ali",
        "telephone": "0600000000",
        "vehicule": "Moto",
    }
    driver = create(client, "livreurs", {**driver_data, "id_zone": zone["id"]})
    wrong_driver = create(
        client, "livreurs", {**driver_data, "id_zone": other_zone["id"]}
    )
    parcel = create(
        client,
        "colis",
        {
            "description": "Livres",
            "poids": 2,
            "ville_destination": "Safi",
            "id_client_expediteur": sender["id"],
            "id_destinataire": recipient["id"],
            "id_zone": zone["id"],
        },
    )
    return parcel, driver, wrong_driver, other_zone


def test_full_lifecycle(client, tmp_path, monkeypatch):
    monkeypatch.setattr(service, "PROOF_DIR", tmp_path)
    parcel, driver, wrong_driver, other_zone = prepare_parcel(client)
    url = f"{API}/colis/{parcel['id']}"
    assert [
        item["statut"] for item in client.get(f"{url}/historique").json()
    ] == ["créé"]
    assert (
        client.patch(f"{url}/statut", json={"statut": "collecté"}).status_code
        == 400
    )
    assert (
        client.patch(
            f"{url}/livreur", json={"id_livreur": wrong_driver["id"]}
        ).status_code
        == 400
    )
    assert (
        client.patch(
            f"{url}/livreur", json={"id_livreur": driver["id"]}
        ).status_code
        == 200
    )
    assert (
        len(client.get(f"{API}/colis?id_livreur={driver['id']}").json()) == 1
    )
    assert (
        client.get(f"{API}/colis?id_livreur={wrong_driver['id']}").json() == []
    )
    assert (
        client.patch(
            f"{API}/livreurs/{driver['id']}",
            json={"id_zone": other_zone["id"]},
        ).status_code
        == 400
    )
    assert (
        client.patch(f"{url}/statut", json={"statut": "livré"}).status_code
        == 400
    )
    for status in ["collecté", "en stock", "en transit"]:
        assert (
            client.patch(f"{url}/statut", json={"statut": status}).status_code
            == 200
        )
    assert (
        client.patch(f"{url}/statut", json={"statut": "livré"}).status_code
        == 400
    )
    assert (
        client.post(
            f"{url}/preuve", files={"file": ("fake.pdf", b"not a pdf")}
        ).status_code
        == 400
    )
    # Tiny synthetic file: tests upload handling, not actual PDF rendering.
    files = {"file": ("preuve.pdf", b"%PDF-1.4\n%%EOF", "application/pdf")}
    assert client.post(f"{url}/preuve", files=files).status_code == 200
    assert (
        client.patch(f"{url}/statut", json={"statut": "livré"}).status_code
        == 200
    )
    tracking = client.get(f"{API}/colis/suivi/{parcel['numero_suivi']}").json()
    assert tracking["statut"] == "livré"
    assert [
        item["statut"] for item in tracking["historique"]
    ] == service.STATUTS
    assert client.delete(url).status_code == 409


def test_delete_unassigned_request(client):
    parcel, _, _, _ = prepare_parcel(client)
    url = f"{API}/colis/{parcel['id']}"
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404
