from src.app import create_app
from src.joc import PALS, Baralla, Carta, crear_baralla


def _cartes(valors):
    pals = list(PALS)
    return [
        Carta(pals[i % len(pals)], valor)
        for i, valor in enumerate(valors.split(","))
    ]


def _aplicacio_amb_baralles(llista_valors):
    baralles = []
    for valors in llista_valors:
        inicials = _cartes(valors)
        baralles.append(
            inicials + [
                carta for carta in crear_baralla() if carta not in inicials
            ]
        )
    pendents = iter(baralles)
    aplicacio = create_app(baralla_factory=lambda: Baralla(next(pendents)))
    aplicacio.config.update(TESTING=True, SECRET_KEY="proves")
    return aplicacio


def _estadistiques(
    jugades=0,
    victories=0,
    derrotes=0,
    empats=0,
    naturals=0,
    percentatge=0.0,
    ratxa=None,
    longitud=0,
):
    return {
        "jugades": jugades,
        "victories": victories,
        "derrotes": derrotes,
        "empats": empats,
        "naturals": naturals,
        "percentatge_victories": percentatge,
        "ratxa": {"tipus": ratxa, "longitud": longitud},
    }


def _jugar_ronda(client, aposta=10):
    estat = client.get("/api/estat").get_json()
    ronda = client.post(
        "/api/ronda", json={"revisio": estat["revisio"], "aposta": aposta}
    ).get_json()
    if ronda["estat"] == "TORN_JUGADOR":
        ronda = client.post(
            "/api/plantar", json={"revisio": ronda["revisio"]}
        ).get_json()
    return ronda


def _nova_ronda(client, anterior):
    return client.post(
        "/api/nova-ronda", json={"revisio": anterior["revisio"]}
    ).get_json()


def test_estadistiques_inicials_a_zero(client):
    dades = client.get("/api/estat").get_json()

    assert dades["estadistiques"] == _estadistiques()


def test_victoria_ordinaria_actualitza_comptadors_i_ratxa():
    aplicacio = _aplicacio_amb_baralles(["10,10,10,8"])
    client = aplicacio.test_client()

    resolta = _jugar_ronda(client)

    assert resolta["resultat"] == {"tipus": "victoria", "motiu": "comparacio"}
    assert resolta["estadistiques"] == _estadistiques(
        jugades=1,
        victories=1,
        percentatge=100.0,
        ratxa="V",
        longitud=1,
    )


def test_gs13_sequencia_de_resultats_i_conservacio():
    aplicacio = _aplicacio_amb_baralles(
        ["10,10,10,8", "10,10,8,10", "10,10,8,8", "A,10,K,9"]
    )
    client = aplicacio.test_client()

    primera = _jugar_ronda(client)
    assert primera["estadistiques"] == _estadistiques(
        jugades=1, victories=1, percentatge=100.0, ratxa="V", longitud=1
    )

    _nova_ronda(client, primera)
    segona = _jugar_ronda(client)
    assert segona["estadistiques"] == _estadistiques(
        jugades=2,
        victories=1,
        derrotes=1,
        percentatge=50.0,
        ratxa="D",
        longitud=1,
    )

    _nova_ronda(client, segona)
    tercera = _jugar_ronda(client)
    assert tercera["estadistiques"] == _estadistiques(
        jugades=3,
        victories=1,
        derrotes=1,
        empats=1,
        percentatge=33.3,
    )

    _nova_ronda(client, tercera)
    quarta = _jugar_ronda(client)
    assert quarta["resultat"] == {"tipus": "victoria", "motiu": "natural"}
    assert quarta["saldo_meitats"] == 2030
    assert quarta["estadistiques"] == _estadistiques(
        jugades=4,
        victories=2,
        derrotes=1,
        empats=1,
        naturals=1,
        percentatge=50.0,
        ratxa="V",
        longitud=1,
    )

    preparada = _nova_ronda(client, quarta)
    assert preparada["estat"] == "PREPARADA"
    assert preparada["estadistiques"] == quarta["estadistiques"]


def test_dues_victories_donen_ratxa_2V():
    aplicacio = _aplicacio_amb_baralles(["10,10,10,8", "10,10,10,8"])
    client = aplicacio.test_client()

    primera = _jugar_ronda(client)
    _nova_ronda(client, primera)
    segona = _jugar_ronda(client)

    assert segona["estadistiques"] == _estadistiques(
        jugades=2, victories=2, percentatge=100.0, ratxa="V", longitud=2
    )


def test_un_empat_posa_la_ratxa_a_zero():
    aplicacio = _aplicacio_amb_baralles(["10,10,10,8", "10,10,8,8"])
    client = aplicacio.test_client()

    primera = _jugar_ronda(client)
    _nova_ronda(client, primera)
    segona = _jugar_ronda(client)

    assert segona["estadistiques"] == _estadistiques(
        jugades=2,
        victories=1,
        empats=1,
        percentatge=50.0,
    )


def test_dues_derrotes_donen_ratxa_2D():
    aplicacio = _aplicacio_amb_baralles(["10,10,8,10", "10,10,8,10"])
    client = aplicacio.test_client()

    primera = _jugar_ronda(client)
    _nova_ronda(client, primera)
    segona = _jugar_ronda(client)

    assert segona["estadistiques"] == _estadistiques(
        jugades=2, derrotes=2, percentatge=0.0, ratxa="D", longitud=2
    )


def test_natural_empatat_compta_natural_i_empat_sense_victoria():
    aplicacio = _aplicacio_amb_baralles(["A,A,K,Q"])
    client = aplicacio.test_client()

    resolta = _jugar_ronda(client)

    assert resolta["resultat"] == {"tipus": "empat", "motiu": "natural"}
    assert resolta["estadistiques"] == _estadistiques(
        jugades=1, empats=1, naturals=1, percentatge=0.0
    )


def test_les_estadistiques_no_canvien_en_demanar_sense_resoldre():
    aplicacio = _aplicacio_amb_baralles(["10,10,6,9,3,2"])
    client = aplicacio.test_client()
    inici = client.get("/api/estat").get_json()
    torn = client.post(
        "/api/ronda", json={"revisio": inici["revisio"], "aposta": 10}
    ).get_json()
    assert torn["estat"] == "TORN_JUGADOR"

    demanat = client.post(
        "/api/demanar", json={"revisio": torn["revisio"]}
    ).get_json()

    assert demanat["estat"] == "TORN_JUGADOR"
    assert demanat["estadistiques"] == _estadistiques()


def test_les_estadistiques_sactualitzen_una_sola_vegada():
    aplicacio = _aplicacio_amb_baralles(["10,10,10,8"])
    client = aplicacio.test_client()
    inici = client.get("/api/estat").get_json()
    torn = client.post(
        "/api/ronda", json={"revisio": inici["revisio"], "aposta": 10}
    ).get_json()
    resolta = client.post(
        "/api/plantar", json={"revisio": torn["revisio"]}
    ).get_json()
    esperades = _estadistiques(
        jugades=1, victories=1, percentatge=100.0, ratxa="V", longitud=1
    )
    assert resolta["estadistiques"] == esperades

    for revisio in (torn["revisio"], resolta["revisio"]):
        resposta = client.post("/api/plantar", json={"revisio": revisio})

        assert resposta.status_code == 409
        assert client.get("/api/estat").get_json()["estadistiques"] == esperades
