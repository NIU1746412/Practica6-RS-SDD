import random

import pytest

from src.joc import PALS, VALORS, Baralla, Carta, calcular_punts, crear_baralla


def _cartes(valors):
    pals = list(PALS)
    return [Carta(pals[i % len(pals)], valor) for i, valor in enumerate(valors.split(","))]


def test_baralla_nova_te_52_cartes_uniques():
    cartes = crear_baralla()

    assert len(PALS) == 4
    assert len(VALORS) == 13
    assert len(cartes) == 52
    assert len(set(cartes)) == 52
    for pal in PALS:
        for valor in VALORS:
            assert Carta(pal, valor) in cartes


def test_extreure_no_repte_cartes():
    baralla = Baralla()

    extretes = [baralla.extreure() for _ in range(52)]

    assert len(set(extretes)) == 52
    assert set(extretes) == set(crear_baralla())
    assert baralla.cartes_restants == 0
    with pytest.raises(IndexError):
        baralla.extreure()


def test_baralla_controlada_conserva_ordre_i_no_modifica_origen():
    cartes = [
        Carta("cors", "10"),
        Carta("diamants", "9"),
        Carta("piques", "7"),
        Carta("trebols", "K"),
    ]

    baralla = Baralla(cartes)
    primera = baralla.extreure()

    assert primera == cartes[0]
    assert cartes == [
        Carta("cors", "10"),
        Carta("diamants", "9"),
        Carta("piques", "7"),
        Carta("trebols", "K"),
    ]
    assert baralla.cartes_restants == 3
    assert [baralla.extreure() for _ in range(3)] == cartes[1:]


def test_barrejar_conserva_les_52_cartes_uniques():
    baralla = Baralla()

    baralla.barrejar(rng=random.Random(1))
    extretes = [baralla.extreure() for _ in range(52)]

    assert len(set(extretes)) == 52
    assert set(extretes) == set(crear_baralla())


@pytest.mark.parametrize(
    "valors,punts",
    [
        ("A,K", 21),
        ("A,6", 17),
        ("A,A,9", 21),
        ("A,A,9,K", 21),
        ("A,6,K", 17),
        ("K,Q,2", 22),
    ],
)
def test_puntuacio_gs03(valors, punts):
    assert calcular_punts(_cartes(valors)) == punts


@pytest.mark.parametrize(
    "valors,punts",
    [
        ("A,A,K,Q", 22),
        ("A,A,A", 13),
        ("A,A,A,A", 14),
    ],
)
def test_diversos_asos_escullen_el_maxim_sense_passar_o_el_minim(valors, punts):
    assert calcular_punts(_cartes(valors)) == punts
