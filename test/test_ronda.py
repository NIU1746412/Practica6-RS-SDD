import threading

import pytest

from src.app import create_app
from src.joc import Baralla, Carta, crear_baralla

COOKIE = "sessio"


def _cartes(valors):
    pals = ("cors", "diamants", "piques", "trebols")
    return [
        Carta(pals[i % len(pals)], valor)
        for i, valor in enumerate(valors.split(","))
    ]


def _aplicacio_amb_baralla(valors):
    inicials = _cartes(valors)
    cartes = inicials + [
        carta for carta in crear_baralla() if carta not in inicials
    ]
    aplicacio = create_app(baralla_factory=lambda: Baralla(cartes))
    aplicacio.config.update(TESTING=True, SECRET_KEY="proves")
    return aplicacio


def _iniciar(client):
    estat = client.get("/api/estat").get_json()
    return client.post(
        "/api/ronda", json={"revisio": estat["revisio"], "aposta": 10}
    )


def test_iniciar_reparteix_en_ordre_i_oculta_la_carta_del_crupier():
    aplicacio = _aplicacio_amb_baralla("10,9,7,K")
    client = aplicacio.test_client()

    resposta = _iniciar(client)

    assert resposta.status_code == 200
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
    assert dades["estat"] == "TORN_JUGADOR"
    assert dades["revisio"] == 1
    assert dades["saldo_meitats"] == 1980
    assert dades["aposta_meitats"] == 20
    assert dades["jugador"] == {
        "cartes": [
            {"pal": "cors", "valor": "10"},
            {"pal": "piques", "valor": "7"},
        ],
        "punts": 17,
    }
    assert dades["crupier"] == {
        "cartes": [{"pal": "diamants", "valor": "9"}],
        "punts": 9,
        "ocultes": 1,
    }
    assert dades["resultat"] is None
    assert dades["cartes_restants"] == 48

    text = resposta.get_data(as_text=True)
    assert "K" not in text
    assert "trebols" not in text
    assert '"punts":19' not in text
    assert "baralla" not in text


def test_repetir_inici_retorna_409_i_conserva_la_ronda():
    aplicacio = _aplicacio_amb_baralla("10,9,7,K")
    client = aplicacio.test_client()
    inicial = client.get("/api/estat").get_json()
    primera = client.post(
        "/api/ronda", json={"revisio": inicial["revisio"], "aposta": 10}
    )
    dades = primera.get_json()

    for revisio in (inicial["revisio"], dades["revisio"]):
        resposta = client.post("/api/ronda", json={"revisio": revisio})

        assert resposta.status_code == 409
        assert resposta.get_json() == {"error": "Accio no permesa"}
        assert client.get("/api/estat").get_json() == dades


@pytest.mark.parametrize(
    "cors",
    [
        {},
        {"revisio": True},
        {"revisio": False},
        {"revisio": "0"},
        {"revisio": 0.0},
        {"revisio": None},
    ],
)
def test_revisio_invalida_retorna_400_sense_canvis(cors):
    aplicacio = create_app()
    aplicacio.config.update(TESTING=True, SECRET_KEY="proves")
    client = aplicacio.test_client()
    inicial = client.get("/api/estat").get_json()

    resposta = client.post("/api/ronda", json=cors)

    assert resposta.status_code == 400
    assert resposta.get_json() == {"error": "Peticio invalida"}
    assert client.get("/api/estat").get_json() == inicial


def test_json_malformat_retorna_400_sense_canvis():
    aplicacio = create_app()
    aplicacio.config.update(TESTING=True, SECRET_KEY="proves")
    client = aplicacio.test_client()
    inicial = client.get("/api/estat").get_json()

    resposta = client.post(
        "/api/ronda", data="{aixo no es json", content_type="application/json"
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"error": "Peticio invalida"}
    assert client.get("/api/estat").get_json() == inicial


def test_inici_sense_sessio_retorna_409():
    aplicacio = create_app()
    aplicacio.config.update(TESTING=True, SECRET_KEY="proves")
    client = aplicacio.test_client()

    resposta = client.post("/api/ronda", json={"revisio": 0})

    assert resposta.status_code == 409
    assert resposta.get_json() == {"error": "Accio no permesa"}
    assert resposta.headers.get("Set-Cookie") is None
    assert client.get("/api/estat").get_json()["estat"] == "PREPARADA"


def test_error_de_format_despres_de_iniciar_no_modifica_la_ronda():
    aplicacio = _aplicacio_amb_baralla("10,9,7,K")
    client = aplicacio.test_client()
    dades = _iniciar(client).get_json()

    resposta = client.post("/api/ronda", json={"revisio": True})

    assert resposta.status_code == 400
    assert client.get("/api/estat").get_json() == dades


def test_un_client_no_veu_la_ronda_dun_altre(app):
    client_a = app.test_client()
    client_b = app.test_client()
    estat_a = client_a.get("/api/estat").get_json()
    estat_b = client_b.get("/api/estat").get_json()

    resposta = client_a.post(
        "/api/ronda", json={"revisio": estat_a["revisio"], "aposta": 10}
    )

    assert resposta.status_code == 200
    assert client_b.get("/api/estat").get_json() == estat_b


def test_doble_inici_simultani_amb_la_mateixa_revisio():
    aplicacio = _aplicacio_amb_baralla("10,9,7,K")
    client_inicial = aplicacio.test_client()
    estat = client_inicial.get("/api/estat").get_json()
    valor = client_inicial.get_cookie(COOKIE).value

    barrera = threading.Barrier(2)
    resultats = []

    def iniciar():
        client = aplicacio.test_client()
        client.set_cookie(COOKIE, valor)
        barrera.wait(timeout=5)
        resposta = client.post(
            "/api/ronda", json={"revisio": estat["revisio"], "aposta": 10}
        )
        resultats.append(resposta.status_code)

    fils = [threading.Thread(target=iniciar) for _ in range(2)]
    for fil in fils:
        fil.start()
    for fil in fils:
        fil.join()

    assert sorted(resultats) == [200, 409]
    final = client_inicial.get("/api/estat").get_json()
    assert final["revisio"] == 1
    assert final["cartes_restants"] == 48
