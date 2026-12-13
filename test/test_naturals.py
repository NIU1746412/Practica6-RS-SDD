import pytest

from src.app import create_app
from src.joc import PALS, Baralla, Carta, Ronda, crear_baralla

COOKIE = "sessio"


def _cartes(valors):
    pals = list(PALS)
    return [
        Carta(pals[i % len(pals)], valor)
        for i, valor in enumerate(valors.split(","))
    ]


def _ronda(valors, aposta_meitats=0):
    return Ronda(Baralla(_cartes(valors)), aposta_meitats)


def _aplicacio_amb_baralla(valors):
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


@pytest.mark.parametrize(
    "valors,resultat",
    [
        ("A,10,K,9", {"tipus": "victoria", "motiu": "natural"}),
        ("A,A,K,Q", {"tipus": "empat", "motiu": "natural"}),
        ("10,A,9,Q", {"tipus": "derrota", "motiu": "natural"}),
    ],
)
def test_gs11_natural_resol_en_repartir(valors, resultat):
    ronda = _ronda(valors, aposta_meitats=20)

    assert ronda.estat == "RESOLTA"
    assert ronda.resultat == resultat
    assert ronda.ocultes == 0


def test_natural_no_deixa_robar_al_crupier_encara_que_tingui_menys_de_17():
    ronda = _ronda("A,10,K,6,2", aposta_meitats=20)

    assert ronda.estat == "RESOLTA"
    assert ronda.resultat == {"tipus": "victoria", "motiu": "natural"}
    assert ronda.punts_crupier() == 16
    assert len(ronda.crupier) == 2
    assert ronda.baralla.cartes_restants == 1


def test_un_21_de_tres_cartes_no_es_natural_i_compara_ordinariament():
    ronda = _ronda("7,10,7,8,7,2", aposta_meitats=20)
    assert ronda.estat == "TORN_JUGADOR"

    ronda.demanar()

    assert ronda.punts_jugador() == 21
    assert ronda.estat == "RESOLTA"
    assert ronda.resultat == {"tipus": "victoria", "motiu": "comparacio"}
    assert "natural" not in str(ronda.resultat).lower()


@pytest.mark.parametrize(
    "valors,aposta_meitats,retorn_meitats,benefici_meitats",
    [
        ("10,10,8,10", 100, 0, -100),
        ("10,10,8,8", 100, 100, 0),
        ("10,10,10,8", 100, 200, 100),
        ("A,10,K,9", 100, 250, 150),
        ("A,10,K,9", 22, 55, 33),
        ("A,A,K,Q", 100, 100, 0),
    ],
)
def test_retorn_brut_i_benefici_net(
    valors, aposta_meitats, retorn_meitats, benefici_meitats
):
    ronda = _ronda(valors, aposta_meitats=aposta_meitats)

    ronda.resoldre()

    assert ronda.retorn_brut_meitats() == retorn_meitats
    assert ronda.benefici_net_meitats() == benefici_meitats


@pytest.mark.parametrize(
    "valors,aposta,resultat,saldo_meitats",
    [
        ("10,10,8,10", 50, {"tipus": "derrota", "motiu": "comparacio"}, 1900),
        ("10,10,8,8", 50, {"tipus": "empat", "motiu": "comparacio"}, 2000),
        ("10,10,10,8", 50, {"tipus": "victoria", "motiu": "comparacio"}, 2100),
        ("A,10,K,9", 50, {"tipus": "victoria", "motiu": "natural"}, 2150),
        ("A,10,K,9", 11, {"tipus": "victoria", "motiu": "natural"}, 2033),
    ],
)
def test_gs12_liquidacio_exacta_una_sola_vegada(
    valors, aposta, resultat, saldo_meitats
):
    aplicacio = _aplicacio_amb_baralla(valors)
    client = aplicacio.test_client()

    resposta = _iniciar(client, aposta)

    assert resposta.status_code == 200
    dades = resposta.get_json()
    if dades["estat"] == "TORN_JUGADOR":
        dades = client.post(
            "/api/plantar", json={"revisio": dades["revisio"]}
        ).get_json()
    assert dades["estat"] == "RESOLTA"
    assert dades["resultat"] == resultat
    assert dades["saldo_meitats"] == saldo_meitats
    assert dades["aposta_meitats"] == aposta * 2


def test_gs11_natural_del_jugador_bloqueja_les_accions_humanes():
    aplicacio = _aplicacio_amb_baralla("A,10,K,6,2")
    client = aplicacio.test_client()
    dades = _iniciar(client).get_json()
    assert dades["resultat"] == {"tipus": "victoria", "motiu": "natural"}
    assert dades["saldo_meitats"] == 2030

    for ruta in ("/api/demanar", "/api/plantar"):
        resposta = client.post(ruta, json={"revisio": dades["revisio"]})

        assert resposta.status_code == 409
        assert client.get("/api/estat").get_json() == dades


def test_repetir_el_tancament_no_torna_a_pagar():
    aplicacio = _aplicacio_amb_baralla("10,10,10,8")
    client = aplicacio.test_client()
    inici = _iniciar(client).get_json()
    resolta = client.post(
        "/api/plantar", json={"revisio": inici["revisio"]}
    ).get_json()
    assert resolta["estat"] == "RESOLTA"
    assert resolta["saldo_meitats"] == 2020

    for revisio in (inici["revisio"], resolta["revisio"]):
        resposta = client.post("/api/plantar", json={"revisio": revisio})

        assert resposta.status_code == 409
        assert client.get("/api/estat").get_json() == resolta


def test_21_ordinari_guanya_i_liquida_el_retorn_doblement():
    aplicacio = _aplicacio_amb_baralla("7,10,7,8,7,2")
    client = aplicacio.test_client()
    inici = _iniciar(client).get_json()
    assert inici["jugador"]["punts"] == 14
    assert inici["estat"] == "TORN_JUGADOR"

    resposta = client.post(
        "/api/demanar", json={"revisio": inici["revisio"]}
    )

    dades = resposta.get_json()
    assert dades["jugador"]["punts"] == 21
    assert dades["estat"] == "RESOLTA"
    assert dades["resultat"] == {"tipus": "victoria", "motiu": "comparacio"}
    assert dades["saldo_meitats"] == 2020
