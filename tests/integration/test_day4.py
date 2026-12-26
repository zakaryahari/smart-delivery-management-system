from tests.integration.test_day3 import API, prepare_parcel


def test_search(client):
    parcel, driver, _, _ = prepare_parcel(client)
    for module in ["clients", "livreurs", "destinataires"]:
        assert client.get(f"{API}/{module}?q=ali").json()
        assert client.get(f"{API}/{module}?q=unknown").json() == []
    rows = client.get(f"{API}/livreurs?id_zone={driver['id_zone']}").json()
    assert rows == [driver]
    rows = client.get(
        f"{API}/colis", params={"q": parcel["numero_suivi"]}
    ).json()
    assert rows == [parcel]


def test_filters(client):
    parcel, _, _, other = prepare_parcel(client)
    url = f"{API}/colis"
    filters = {
        "statut": "créé",
        "ville": "safi",
        "priorite": "normale",
        "q": "liv",
    }
    assert client.get(url, params=filters).json() == [parcel]
    assert client.get(url, params={"id_zone": other["id"]}).json() == []
    assert client.get(url + "?priorite=haute").json() == []


def test_sort_and_page(client):
    prepare_parcel(client)
    url = f"{API}/zones?sort_by=nom&order=asc&limit=1"
    assert client.get(url).json()[0]["nom"] == "Rabat"
    assert client.get(url + "&offset=1").json()[0]["nom"] == "Safi"


def test_invalid_query(client):
    for query in ["limit=101", "offset=-1", "order=wrong", "sort_by=secret"]:
        assert client.get(f"{API}/colis?{query}").status_code == 422
