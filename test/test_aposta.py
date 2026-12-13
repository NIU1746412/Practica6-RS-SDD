import threading

import pytest

from src.app import create_app
from src.joc import Baralla, Carta, crear_baralla

COOKIE = "sessio"
CAMPS_AMPLIATS_21 = {"saldo_meitats", "aposta_meitats"}


def _cartes(valors):
    pals = ("cors", "diamants", "piques", "trebols")
    return [
        Carta(pals[i % len(pals)], valor)
        for i, valor in enumerate(valors.split(","))
    ]


def _aplicacio_amb_baralla(valors="10,9,7,K"):
    inicials = _cartes(valors)
    cartes = inicials + [
        carta for carta in crear_baralla() if carta not in inicials
    ]
    aplicacio = create_app(baralla_factory=lambda: Baralla(cartes))
    aplicacio.config.update(TESTING=True, SECRET_KEY="proves")
    return aplicacio


def _iniciar(client, aposta=10):
    estat = client.get("/api/estat").get_json()
    return client.post(
        "/api/ronda",
        json={"revisio": estat["revisio"], "aposta": aposta},
    )


def test_una_sessio_nova_te_saldo_de_1000_fitxes_i_aposta_zero(client):
    dades = client.get("/api/estat").get_json()

    assert dades["saldo_meitats"] == 2000
    assert dades["aposta_meitats"] == 0
    assert CAMPS_AMPLIATS_21 <= set(dades)


@pytest.mark.parametrize(
    "aposta,saldo_meitats,aposta_meitats",
    [
        (10, 1980, 20),
        (11, 1978, 22),
        (50, 1900, 100),
        (1000, 0, 2000),
    ],
)
def test_aposta_valida_es_descompta_una_sola_vegada(
    aposta, saldo_meitats, aposta_meitats
):
    aplicacio = _aplicacio_amb_baralla()
    client = aplicacio.test_client()
    inicial = client.get("/api/estat").get_json()

    resposta = client.post(
        "/api/ronda",
        json={"revisio": inicial["revisio"], "aposta": aposta},
    )

    assert resposta.status_code == 200
    dades = resposta.get_json()
    assert dades["estat"] == "TORN_JUGADOR"
    assert dades["saldo_meitats"] == saldo_meitats
    assert dades["aposta_meitats"] == aposta_meitats
    assert dades["revisio"] == inicial["revisio"] + 1
    assert client.get("/api/estat").get_json() == dades


@pytest.mark.parametrize(
    "aposta",
    [0, -10, 9, 1001, 10.5, "50", True, False, None],
)
def test_aposta_invalida_retorna_400_sense_cap_canvi(aposta):
    aplicacio = _aplicacio_amb_baralla()
    client = aplicacio.test_client()
    inicial = client.get("/api/estat").get_json()

    resposta = client.post(
        "/api/ronda",
        json={"revisio": inicial["revisio"], "aposta": aposta},
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"error": "Aposta invalida"}
    assert client.get("/api/estat").get_json() == inicial


def test_aposta_absent_retorna_400_sense_cap_canvi():
    aplicacio = _aplicacio_amb_baralla()
    client = aplicacio.test_client()
    inicial = client.get("/api/estat").get_json()

    resposta = client.post("/api/ronda", json={"revisio": inicial["revisio"]})

    assert resposta.status_code == 400
    assert resposta.get_json() == {"error": "Aposta invalida"}
    assert client.get("/api/estat").get_json() == inicial


def test_revisio_invalida_te_prioritat_sobre_la_aposta():
    aplicacio = _aplicacio_amb_baralla()
    client = aplicacio.test_client()
    inicial = client.get("/api/estat").get_json()

    resposta = client.post(
        "/api/ronda", json={"revisio": True, "aposta": 0}
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"error": "Peticio invalida"}
    assert client.get("/api/estat").get_json() == inicial


def test_fora_de_preparada_retorna_409_encara_que_laposta_sigui_invalida():
    aplicacio = _aplicacio_amb_baralla()
    client = aplicacio.test_client()
    inici = _iniciar(client, aposta=50).get_json()

    resposta = client.post(
        "/api/ronda", json={"revisio": inici["revisio"], "aposta": 0}
    )

    assert resposta.status_code == 409
    assert resposta.get_json() == {"error": "Accio no permesa"}
    assert client.get("/api/estat").get_json() == inici


def test_la_aposta_activa_no_es_pot_modificar_durant_la_ronda():
    aplicacio = _aplicacio_amb_baralla()
    client = aplicacio.test_client()
    inici = _iniciar(client, aposta=50).get_json()
    assert inici["aposta_meitats"] == 100

    resposta = client.post(
        "/api/ronda", json={"revisio": inici["revisio"], "aposta": 100}
    )

    assert resposta.status_code == 409
    final = client.get("/api/estat").get_json()
    assert final == inici
    assert final["saldo_meitats"] == 1900
    assert final["aposta_meitats"] == 100


def test_demanar_i_plantar_no_modifiquen_el_saldo():
    aplicacio = _aplicacio_amb_baralla("10,10,6,9,3,2")
    client = aplicacio.test_client()
    inici = _iniciar(client, aposta=50).get_json()
    assert inici["saldo_meitats"] == 1900

    torn = client.post(
        "/api/demanar", json={"revisio": inici["revisio"]}
    ).get_json()
    assert torn["saldo_meitats"] == 1900
    assert torn["aposta_meitats"] == 100

    resolta = client.post(
        "/api/plantar", json={"revisio": torn["revisio"]}
    ).get_json()
    assert resolta["saldo_meitats"] == 1900
    assert resolta["aposta_meitats"] == 100


def test_doble_inici_simultani_descompta_la_aposta_una_sola_vegada():
    aplicacio = _aplicacio_amb_baralla()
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
            "/api/ronda",
            json={"revisio": estat["revisio"], "aposta": 50},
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
    assert final["saldo_meitats"] == 1900
    assert final["aposta_meitats"] == 100
