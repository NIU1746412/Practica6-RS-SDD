import pytest

from src.joc import PALS, Baralla, Carta, Ronda


def _cartes(valors):
    pals = list(PALS)
    return [
        Carta(pals[i % len(pals)], valor)
        for i, valor in enumerate(valors.split(","))
    ]


def _ronda(valors):
    return Ronda(Baralla(_cartes(valors)))


@pytest.mark.parametrize(
    "valors,punts,nombre",
    [
        ("10,10,8,6,2", 18, 1),
        ("10,A,8,6,K", 17, 0),
        ("10,10,8,7,2", 17, 0),
        ("10,A,8,5,K,2", 18, 2),
    ],
)
def test_gs05_crupier_dema_fins_a_17_i_es_planta_amb_17_suau(
    valors, punts, nombre
):
    ronda = _ronda(valors)
    assert ronda.punts_jugador() == 18

    ronda.resoldre()

    assert ronda.punts_crupier() == punts
    assert len(ronda.crupier) - 2 == nombre
    assert ronda.estat == "RESOLTA"
    assert ronda.ocultes == 0


@pytest.mark.parametrize(
    "valors,punts_jugador,punts_crupier,tipus,motiu",
    [
        ("10,10,8,6,6", 18, 22, "victoria", "exces"),
        ("10,10,10,8", 20, 18, "victoria", "comparacio"),
        ("10,10,8,8", 18, 18, "empat", "comparacio"),
        ("10,10,8,10", 18, 20, "derrota", "comparacio"),
    ],
)
def test_gs06_compara_mans_finals_i_resol_una_sola_vegada(
    valors, punts_jugador, punts_crupier, tipus, motiu
):
    ronda = _ronda(valors)
    assert ronda.punts_jugador() == punts_jugador

    ronda.resoldre()

    assert ronda.punts_crupier() == punts_crupier
    assert ronda.resultat == {"tipus": tipus, "motiu": motiu}
    assert ronda.estat == "RESOLTA"
    assert ronda.ocultes == 0


def test_rf06_jugador_passat_revela_sense_demanar_al_crupier():
    ronda = _ronda("10,10,8,6,2")
    ronda.jugador.append(Carta("cors", "5"))
    restants = ronda.baralla.cartes_restants

    ronda.resoldre()

    assert ronda.punts_jugador() > 21
    assert ronda.resultat == {"tipus": "derrota", "motiu": "exces"}
    assert ronda.estat == "RESOLTA"
    assert ronda.ocultes == 0
    assert ronda.punts_crupier() == 16
    assert ronda.baralla.cartes_restants == restants


def test_resolucio_unica_no_torna_a_jugar_ni_canviar_el_resultat():
    ronda = _ronda("10,10,8,6,2")
    ronda.resoldre()
    punts = ronda.punts_crupier()
    restants = ronda.baralla.cartes_restants
    resultat = ronda.resultat

    ronda.resoldre()

    assert ronda.punts_crupier() == punts
    assert ronda.baralla.cartes_restants == restants
    assert ronda.resultat == resultat
    assert ronda.estat == "RESOLTA"
