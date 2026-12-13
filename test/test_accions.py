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


def _post(client, ruta, revisio):
    return client.post(ruta, json={"revisio": revisio})


def test_demanar_afegeix_carta_i_conserva_el_torn():
    aplicacio = _aplicacio_amb_baralla("5,10,6,9,3")
    client = aplicacio.test_client()
    inici = _iniciar(client).get_json()
    assert inici["jugador"]["punts"] == 11
    assert inici["crupier"] == {
        "cartes": [{"pal": "diamants", "valor": "10"}],
        "punts": 10,
        "ocultes": 1,
    }

    resposta = _post(client, "/api/demanar", inici["revisio"])

    assert resposta.status_code == 200
    dades = resposta.get_json()
    assert dades["estat"] == "TORN_JUGADOR"
    assert dades["revisio"] == inici["revisio"] + 1
    assert dades["jugador"]["punts"] == 14
    assert [carta["valor"] for carta in dades["jugador"]["cartes"]] == [
        "5",
        "6",
        "3",
    ]
    assert dades["crupier"]["ocultes"] == 1
    assert dades["resultat"] is None
    assert dades["cartes_restants"] == 47


def test_demanar_fins_a_21_executa_el_torn_del_crupier():
    aplicacio = _aplicacio_amb_baralla("10,10,5,6,6,7")
    client = aplicacio.test_client()
    inici = _iniciar(client).get_json()
    assert inici["jugador"]["punts"] == 15

    resposta = _post(client, "/api/demanar", inici["revisio"])

    assert resposta.status_code == 200
    dades = resposta.get_json()
    assert dades["jugador"]["punts"] == 21
    assert dades["estat"] == "RESOLTA"
    assert dades["revisio"] == inici["revisio"] + 1
    assert dades["crupier"]["ocultes"] == 0
    assert dades["crupier"]["punts"] == 23
    assert len(dades["crupier"]["cartes"]) == 3
    assert dades["resultat"] == {"tipus": "victoria", "motiu": "exces"}


def test_demanar_i_passar_se_revela_sense_torn_del_crupier():
    aplicacio = _aplicacio_amb_baralla("10,10,8,6,K,2")
    client = aplicacio.test_client()
    inici = _iniciar(client).get_json()
    assert inici["jugador"]["punts"] == 18

    resposta = _post(client, "/api/demanar", inici["revisio"])

    assert resposta.status_code == 200
    dades = resposta.get_json()
    assert dades["jugador"]["punts"] == 28
    assert dades["estat"] == "RESOLTA"
    assert dades["crupier"]["ocultes"] == 0
    assert dades["crupier"]["punts"] == 16
    assert len(dades["crupier"]["cartes"]) == 2
    assert dades["resultat"] == {"tipus": "derrota", "motiu": "exces"}


def test_demanar_amb_21_inicial_retorna_409_i_es_pot_plantar():
    aplicacio = _aplicacio_amb_baralla("A,10,K,6,2")
    client = aplicacio.test_client()
    inici = _iniciar(client).get_json()
    assert inici["jugador"]["punts"] == 21
    assert inici["estat"] == "TORN_JUGADOR"

    resposta = _post(client, "/api/demanar", inici["revisio"])

    assert resposta.status_code == 409
    assert resposta.get_json() == {"error": "Accio no permesa"}
    assert client.get("/api/estat").get_json() == inici

    resposta = _post(client, "/api/plantar", inici["revisio"])

    assert resposta.status_code == 200
    assert resposta.get_json()["estat"] == "RESOLTA"


@pytest.mark.parametrize(
    "valors,punts_jugador,punts_crupier,resultat",
    [
        (
            "10,10,8,6,6",
            18,
            22,
            {"tipus": "victoria", "motiu": "exces"},
        ),
        (
            "10,10,10,8",
            20,
            18,
            {"tipus": "victoria", "motiu": "comparacio"},
        ),
        (
            "10,10,8,8",
            18,
            18,
            {"tipus": "empat", "motiu": "comparacio"},
        ),
        (
            "10,10,8,10",
            18,
            20,
            {"tipus": "derrota", "motiu": "comparacio"},
        ),
    ],
)
def test_plantar_compara_les_mans_i_publica_tipus_i_motiu(
    valors, punts_jugador, punts_crupier, resultat
):
    aplicacio = _aplicacio_amb_baralla(valors)
    client = aplicacio.test_client()
    inici = _iniciar(client).get_json()
    assert inici["jugador"]["punts"] == punts_jugador

    resposta = _post(client, "/api/plantar", inici["revisio"])

    assert resposta.status_code == 200
    dades = resposta.get_json()
    assert dades["estat"] == "RESOLTA"
    assert dades["revisio"] == inici["revisio"] + 1
    assert dades["crupier"]["ocultes"] == 0
    assert dades["crupier"]["punts"] == punts_crupier
    assert dades["resultat"] == resultat


def test_nova_ronda_des_de_resolta_deixa_la_taula_preparada():
    aplicacio = _aplicacio_amb_baralla("10,10,8,8")
    client = aplicacio.test_client()
    inici = _iniciar(client).get_json()
    resolta = _post(client, "/api/plantar", inici["revisio"]).get_json()
    assert resolta["estat"] == "RESOLTA"

    resposta = _post(client, "/api/nova-ronda", resolta["revisio"])

    assert resposta.status_code == 200
    dades = resposta.get_json()
    assert dades["estat"] == "PREPARADA"
    assert dades["revisio"] == resolta["revisio"] + 1
    assert dades["jugador"] == {"cartes": [], "punts": 0}
    assert dades["crupier"] == {"cartes": [], "punts": 0, "ocultes": 0}
    assert dades["resultat"] is None
    assert dades["cartes_restants"] is None


@pytest.mark.parametrize(
    "ruta",
    ["/api/demanar", "/api/plantar", "/api/nova-ronda"],
)
def test_accions_rebutjades_a_preparada(ruta):
    aplicacio = create_app()
    aplicacio.config.update(TESTING=True, SECRET_KEY="proves")
    client = aplicacio.test_client()
    inicial = client.get("/api/estat").get_json()

    resposta = _post(client, ruta, inicial["revisio"])

    assert resposta.status_code == 409
    assert resposta.get_json() == {"error": "Accio no permesa"}
    assert client.get("/api/estat").get_json() == inicial


def test_nova_ronda_rebutjada_durant_el_torn_del_jugador():
    aplicacio = _aplicacio_amb_baralla("10,10,8,8")
    client = aplicacio.test_client()
    inici = _iniciar(client).get_json()
    assert inici["estat"] == "TORN_JUGADOR"

    resposta = _post(client, "/api/nova-ronda", inici["revisio"])

    assert resposta.status_code == 409
    assert resposta.get_json() == {"error": "Accio no permesa"}
    assert client.get("/api/estat").get_json() == inici


@pytest.mark.parametrize("ruta", ["/api/demanar", "/api/plantar"])
def test_demanar_i_plantar_rebutjats_quan_la_ronda_esta_resolta(ruta):
    aplicacio = _aplicacio_amb_baralla("10,10,8,8")
    client = aplicacio.test_client()
    inici = _iniciar(client).get_json()
    resolta = _post(client, "/api/plantar", inici["revisio"]).get_json()

    resposta = _post(client, ruta, resolta["revisio"])

    assert resposta.status_code == 409
    assert resposta.get_json() == {"error": "Accio no permesa"}
    assert client.get("/api/estat").get_json() == resolta


@pytest.mark.parametrize(
    "ruta",
    ["/api/demanar", "/api/plantar", "/api/nova-ronda"],
)
@pytest.mark.parametrize(
    "cors",
    [
        {},
        {"revisio": True},
        {"revisio": "0"},
        {"revisio": 0.0},
        {"revisio": None},
    ],
)
def test_format_invalid_a_les_noves_accions_retorna_400_sense_canvis(
    ruta, cors
):
    aplicacio = create_app()
    aplicacio.config.update(TESTING=True, SECRET_KEY="proves")
    client = aplicacio.test_client()
    inicial = client.get("/api/estat").get_json()

    resposta = client.post(ruta, json=cors)

    assert resposta.status_code == 400
    assert resposta.get_json() == {"error": "Peticio invalida"}
    assert client.get("/api/estat").get_json() == inicial


@pytest.mark.parametrize(
    "ruta",
    ["/api/demanar", "/api/plantar", "/api/nova-ronda"],
)
def test_json_malformat_a_les_noves_accions_retorna_400_sense_canvis(ruta):
    aplicacio = create_app()
    aplicacio.config.update(TESTING=True, SECRET_KEY="proves")
    client = aplicacio.test_client()
    inicial = client.get("/api/estat").get_json()

    resposta = client.post(
        ruta, data="{aixo no es json", content_type="application/json"
    )

    assert resposta.status_code == 400
    assert resposta.get_json() == {"error": "Peticio invalida"}
    assert client.get("/api/estat").get_json() == inicial


def test_doble_plantar_simultani_aplica_una_sola_mutacio():
    aplicacio = _aplicacio_amb_baralla("10,10,8,8,2")
    client_inicial = aplicacio.test_client()
    estat = client_inicial.get("/api/estat").get_json()
    valor = client_inicial.get_cookie(COOKIE).value
    inici = client_inicial.post(
        "/api/ronda", json={"revisio": estat["revisio"], "aposta": 10}
    ).get_json()

    barrera = threading.Barrier(2)
    resultats = []

    def plantar():
        client = aplicacio.test_client()
        client.set_cookie(COOKIE, valor)
        barrera.wait(timeout=5)
        resposta = client.post(
            "/api/plantar", json={"revisio": inici["revisio"]}
        )
        resultats.append(resposta.status_code)

    fils = [threading.Thread(target=plantar) for _ in range(2)]
    for fil in fils:
        fil.start()
    for fil in fils:
        fil.join()

    assert sorted(resultats) == [200, 409]
    final = client_inicial.get("/api/estat").get_json()
    assert final["revisio"] == inici["revisio"] + 1
    assert final["estat"] == "RESOLTA"
    assert final["crupier"]["ocultes"] == 0
