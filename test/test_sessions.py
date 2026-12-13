from src.app import create_app
from src.sessions import MagatzemSessions

COOKIE = "sessio"


def test_secret_key_configurada_encara_que_flask_tingui_none():
    aplicacio = create_app()

    assert aplicacio.config.get("SECRET_KEY") is not None
    assert aplicacio.config["SECRET_KEY"] == "desenvolupament"


def test_magatzem_crea_identificadors_unics_i_recupera_la_mateixa_sessio():
    magatzem = MagatzemSessions()

    primera = magatzem.crear()
    segona = magatzem.crear()

    assert primera.identificador != segona.identificador
    assert magatzem.obtenir(primera.identificador) is primera
    assert magatzem.obtenir(segona.identificador) is segona
    assert magatzem.obtenir("inexistent") is None
    assert magatzem.obtenir(None) is None


def test_estat_inicialitza_sessio_i_defineix_cookie_opaca(client):
    resposta = client.get("/api/estat")

    assert resposta.status_code == 200
    galeta = client.get_cookie(COOKIE)
    assert galeta is not None
    assert len(galeta.value) >= 32

    capcalera = resposta.headers.get("Set-Cookie")
    assert f"{COOKIE}={galeta.value}" in capcalera
    assert "HttpOnly" in capcalera
    assert "SameSite=Lax" in capcalera
    assert galeta.value not in resposta.get_data(as_text=True)


def test_consultes_repetides_recuperen_la_mateixa_sessio_i_revisio(client):
    primera = client.get("/api/estat")
    galeta = client.get_cookie(COOKIE)

    segona = client.get("/api/estat")

    assert segona.get_json() == primera.get_json()
    assert client.get_cookie(COOKIE).value == galeta.value
    assert segona.headers.get("Set-Cookie") is None


def test_recarrega_amb_la_cookie_recupera_el_mateix_estat(app):
    primer_client = app.test_client()
    primera = primer_client.get("/api/estat")
    valor = primer_client.get_cookie(COOKIE).value

    segon_client = app.test_client()
    segon_client.set_cookie(COOKIE, valor)
    segona = segon_client.get("/api/estat")

    assert segona.get_json() == primera.get_json()
    assert segona.headers.get("Set-Cookie") is None


def test_clients_independents_reben_cookies_diferents(app):
    client_a = app.test_client()
    client_b = app.test_client()

    client_a.get("/api/estat")
    client_b.get("/api/estat")

    assert client_a.get_cookie(COOKIE).value != client_b.get_cookie(COOKIE).value


def test_sessions_dels_clients_son_independents_i_recuperen_la_revisio(app):
    client_a = app.test_client()
    client_b = app.test_client()
    client_a.get("/api/estat")
    client_b.get("/api/estat")
    valor_a = client_a.get_cookie(COOKIE).value
    valor_b = client_b.get_cookie(COOKIE).value

    magatzem = app.extensions["magatzem_sessions"]
    sessio_a = magatzem.obtenir(valor_a)
    sessio_b = magatzem.obtenir(valor_b)

    assert sessio_a is not sessio_b

    sessio_a.revisio = 7

    assert sessio_b.revisio == 0
    assert client_a.get("/api/estat").get_json()["revisio"] == 7
    assert client_b.get("/api/estat").get_json()["revisio"] == 0

    recarregat = app.test_client()
    recarregat.set_cookie(COOKIE, valor_a)

    assert recarregat.get("/api/estat").get_json()["revisio"] == 7


def test_cookie_desconeguda_crea_una_sessio_nova(app):
    client = app.test_client()
    client.set_cookie(COOKIE, "manipulada")

    resposta = client.get("/api/estat")

    assert resposta.status_code == 200
    assert client.get_cookie(COOKIE).value != "manipulada"
    assert resposta.headers.get("Set-Cookie") is not None


def test_vista_publica_no_exposa_baralla_ni_cartes(client):
    resposta = client.get("/api/estat")
    dades = resposta.get_json()

    assert set(dades) == {
        "estat",
        "revisio",
        "jugador",
        "crupier",
        "resultat",
        "cartes_restants",
        "saldo_meitats",
        "aposta_meitats",
        "estadistiques",
        "historial",
        "bots",
    }
    assert dades["saldo_meitats"] == 2000
    assert dades["aposta_meitats"] == 0
    assert dades["estat"] == "PREPARADA"
    assert dades["jugador"] == {"cartes": [], "punts": 0}
    assert dades["crupier"] == {"cartes": [], "punts": 0, "ocultes": 0}
    assert dades["resultat"] is None
    assert dades["cartes_restants"] is None

    text = resposta.get_data(as_text=True).lower()
    for paraula in ("baralla", "deck", "cors", "diamants", "piques", "trebols"):
        assert paraula not in text


def test_no_existeix_endpoint_de_baralla_controlada(app):
    rutes = [regla.rule.lower() for regla in app.url_map.iter_rules()]

    assert not any("baralla" in ruta for ruta in rutes)
    assert not any("controlada" in ruta for ruta in rutes)
    assert not any("deck" in ruta for ruta in rutes)
