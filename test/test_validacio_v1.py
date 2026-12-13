import pytest

from src.app import create_app
from src.joc import Baralla, Carta, crear_baralla

COOKIE = "sessio"
CAMPS_CONTRACTE = {
    "estat",
    "revisio",
    "jugador",
    "crupier",
    "resultat",
    "cartes_restants",
    "saldo_meitats",
    "aposta_meitats",
}
CAMPS_FUTURS = {
    "estadistiques",
    "historial",
    "bots",
}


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


def _post(client, ruta, revisio):
    return client.post(ruta, json={"revisio": revisio})


def _iniciar(client, revisio, aposta=10):
    return client.post(
        "/api/ronda", json={"revisio": revisio, "aposta": aposta}
    )


def test_la_vista_publica_respecta_el_contracte_actual(client):
    inicial = client.get("/api/estat").get_json()

    assert set(inicial) == CAMPS_CONTRACTE
    assert not (set(inicial) & CAMPS_FUTURS)


def test_la_ronda_en_curs_tambe_respecta_el_contracte_actual():
    aplicacio = _aplicacio_amb_baralla("10,10,6,9,3,2")
    client = aplicacio.test_client()
    inicial = client.get("/api/estat").get_json()

    dades = _iniciar(client, inicial["revisio"]).get_json()

    assert dades["estat"] == "TORN_JUGADOR"
    assert set(dades) == CAMPS_CONTRACTE
    assert not (set(dades) & CAMPS_FUTURS)


def test_no_existeix_cap_endpoint_de_reinici_encara(app):
    rutes = {regla.rule for regla in app.url_map.iter_rules()}

    assert "/api/reiniciar" not in rutes


def test_model_4_3_recorre_el_cicle_public_de_la_ronda():
    aplicacio = _aplicacio_amb_baralla("10,10,6,9,3,2")
    client = aplicacio.test_client()

    preparada = client.get("/api/estat").get_json()
    assert preparada["estat"] == "PREPARADA"

    torn = _iniciar(client, preparada["revisio"]).get_json()
    assert torn["estat"] == "TORN_JUGADOR"
    assert torn["revisio"] == preparada["revisio"] + 1
    assert torn["jugador"]["punts"] == 16

    torn = _post(client, "/api/demanar", torn["revisio"]).get_json()
    assert torn["estat"] == "TORN_JUGADOR"
    assert torn["jugador"]["punts"] == 19

    resolta = _post(client, "/api/plantar", torn["revisio"]).get_json()
    assert resolta["estat"] == "RESOLTA"
    assert resolta["crupier"]["ocultes"] == 0
    assert resolta["resultat"] == {"tipus": "empat", "motiu": "comparacio"}

    nova = _post(client, "/api/nova-ronda", resolta["revisio"]).get_json()
    assert nova["estat"] == "PREPARADA"
    assert nova["jugador"] == {"cartes": [], "punts": 0}
    assert nova["crupier"] == {"cartes": [], "punts": 0, "ocultes": 0}
    assert nova["resultat"] is None
    assert nova["cartes_restants"] is None
    assert nova["aposta_meitats"] == 0
    assert nova["revisio"] == resolta["revisio"] + 1

    assert client.get("/api/estat").get_json() == nova


def test_un_21_inicial_segueix_les_regles_ordinaries_i_no_es_natural():
    aplicacio = _aplicacio_amb_baralla("A,10,K,6,2")
    client = aplicacio.test_client()
    inicial = client.get("/api/estat").get_json()

    torn = _iniciar(client, inicial["revisio"]).get_json()
    assert torn["estat"] == "TORN_JUGADOR"
    assert torn["jugador"]["punts"] == 21
    assert torn["resultat"] is None

    rebutjada = _post(client, "/api/demanar", torn["revisio"])
    assert rebutjada.status_code == 409

    resolta = _post(client, "/api/plantar", torn["revisio"]).get_json()
    assert resolta["estat"] == "RESOLTA"
    assert resolta["crupier"]["punts"] == 18
    assert resolta["resultat"] == {
        "tipus": "victoria",
        "motiu": "comparacio",
    }
    assert "natural" not in str(resolta["resultat"]).lower()


@pytest.mark.parametrize("ruta", ["/api/demanar", "/api/plantar"])
def test_les_accions_de_tancament_no_existeixen_a_preparada(ruta):
    aplicacio = create_app()
    aplicacio.config.update(TESTING=True, SECRET_KEY="proves")
    client = aplicacio.test_client()
    inicial = client.get("/api/estat").get_json()

    resposta = _post(client, ruta, inicial["revisio"])

    assert resposta.status_code == 409
    assert resposta.get_json() == {"error": "Accio no permesa"}
    assert client.get("/api/estat").get_json() == inicial
